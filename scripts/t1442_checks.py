"""T1442: compare every T125, T126, F122 and F123 number with the recount.

usage: t1442_checks.py REPO REVIEWED_JSON OUT_DIR
"""
import csv
import json
import math
import re
import sys
from pathlib import Path

REPORT = 'results/t123_126.md'
TEXTS = ['Voynich A', 'Voynich B', 'Macer verse', 'Dante verse']
OPENINGS = {'Latin hymns (control)': 'Latin hymns', 'Dante': 'Dante verse',
            'Voynich A': 'Voynich A', 'Voynich B': 'Voynich B'}
STEPS = {
    'U01': ('letters in {...} deleted, the loader when the task was logged', 'vx.py:37'),
    'U02': ('only words of a-z kept; words with ?, @ or apostrophes dropped', 'vx.py:38'),
    'U03': ('glyph = cth, ckh, cph, cfh, ch, sh or one letter', 'song_check.py:22'),
    'U04': ('T125 skips lines under 4 words', 't123_126.py:35'),
    'U05': ('chance level: 5 draws shuffling the right-hand glyphs within each bin',
            'mx.py:217; t123_126.py:38'),
    'U06': ('Macer words from texte_edite, j to i, v to u, not corpus.json', 't123_126.py:57'),
    'U07': ('Dante: indented lines from the first verse to END, apostrophes split, the '
            'character table included; T126 pages are 30 lines', 't106_verse.py:23; t123_126.py:71'),
    'U08': ('hymns: whole file, tags stripped, lines of 2-10 words; T126 pages are 30 lines',
            't106_verse.py:29; t123_126.py:70'),
    'U09': ('T126 skips Voynich pages under 4 lines', 't123_126.py:72'),
}
SAME = [
    ('U10', 'gap position (i + 0.5) / (n - 1), five equal bins', 't123_126.py:37'),
    ('U11', '"line mean" is the excess over all gaps of the kept lines', 't123_126.py:38'),
    ('U12', 'T126 shuffles line order within a page; p = (1 + draws >= real) / 201',
     't123_126.py:47'),
]


def pooled_se(p, q):
    pbar = (round(p * 201) - 1 + round(q * 201) - 1 + 1) / (200 + 200 + 2)
    return math.sqrt(pbar * (1 - pbar) / 200)


class Checks:
    def __init__(self):
        self.rows = []

    def exact(self, name, target, value, fmt, source, other='', replay=None):
        shown = fmt(value)
        self.rows.append([name, target, shown, 'exact', 'yes' if shown == target else 'no', source,
                          fmt(other) if other != '' else '', fmt(replay) if replay is not None else ''])

    def drawn(self, name, target, value, tol, fmt, source, other, replay):
        number = float(target.rstrip('%x').replace(',', ''))
        self.rows.append([name, target, fmt(value), f'{tol:.3f}',
                          'yes' if abs(value - number) <= tol else 'no', source,
                          fmt(other), fmt(replay)])


def lines_of(path):
    return list(enumerate(path.read_text(encoding='utf-8').split('\n'), 1))


def main():
    repo, data, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    d = json.loads(data.read_text(encoding='utf-8'))
    own, com, rep = d['reviewed'], d['committed_loader'], d['replay']
    checks = Checks()

    def kept(run, text, k):
        return 100 * run['t125'][text]['bins'][k]['kept']

    def kept_tol(text, k):
        se = 100 * own['t125'][text]['bins'][k]['se']
        return 4 * math.sqrt(se ** 2 * 200 / 5 + se ** 2) + 0.5

    def count(run, text, k):
        return run['t125'][text]['bins'][k]['n']

    percent = '{:.2f}%'.format
    number = '{:,}'.format
    one = '{:.1f}%'.format
    ratio = '{:.3f}'.format
    prob = '{:.4f}'.format

    def opening_tol(text, key):
        o = own['t126'][text]
        se = o['se_shuffled']
        if key == 'shuffled':
            return 4 * math.sqrt(2) * 100 * se + 0.05
        return 4 * math.sqrt(2) * o['ratio'] * se / o['shuffled'] + 0.005

    def p_tol(text, target_p, half):
        value = own['t126'][text]['p']
        if any(x >= 1 or x <= 1 / 201 + 1e-12 for x in (target_p, value)):
            se = pooled_se(target_p, value)
            return 4 * math.sqrt(2) * se + half
        return 4 * math.sqrt((target_p * (1 - target_p) + value * (1 - value)) / 200) + half

    def opening(name, text, key, target, source):
        if key == 'real':
            checks.exact(name, target, 100 * own['t126'][text][key], one, source,
                         100 * com['t126'][text][key], 100 * rep['t126'][text][key])
            return
        if key == 'p':
            half = 0.5 * 10 ** -len(target.split('.')[1])
            checks.drawn(name, target, own['t126'][text][key], p_tol(text, float(target), half),
                         prob, source, com['t126'][text][key], rep['t126'][text][key])
            return
        scale, fmt = (100, '{:.3f}%'.format) if key == 'shuffled' else (1, ratio)
        checks.drawn(name, target, scale * own['t126'][text][key], opening_tol(text, key), fmt,
                     source, scale * com['t126'][text][key], scale * rep['t126'][text][key])

    section = None
    for n, line in lines_of(repo / REPORT):
        if line.startswith('## '):
            section = line[3:7]
        cells = [c.strip() for c in line.strip('|').split('|')]
        source = f'{REPORT}:{n}'
        if section == 'T125' and cells[0] in TEXTS:
            for k, cell in enumerate(cells[1:]):
                share, size = re.fullmatch(r'(\d+%) \(([\d,]+)\)', cell).groups()
                checks.drawn(f'T125 {cells[0]} bin {k + 1} kept', share, kept(own, cells[0], k),
                             kept_tol(cells[0], k), percent, source, kept(com, cells[0], k),
                             kept(rep, cells[0], k))
                checks.exact(f'T125 {cells[0]} bin {k + 1} pairs', size, count(own, cells[0], k),
                             number, source, count(com, cells[0], k), count(rep, cells[0], k))
        if section == 'T126' and cells[0] in OPENINGS:
            text = OPENINGS[cells[0]]
            for key, cell in zip(['real', 'shuffled', 'ratio', 'p'], cells[1:]):
                opening(f'T126 {text} {key}', text, key, cell, source)

    found = {line.split(',')[0]: (n, line) for n, line in lines_of(repo / 'findings.csv')}
    n, line = found['F122']
    source = f'findings.csv:{n}'
    bins = re.search(r'Macer bins ([\d/]+)%', line)[1].split('/')
    for k, share in enumerate(bins):
        checks.drawn(f'F122 Macer bin {k + 1}', share + '%', kept(own, 'Macer verse', k),
                     kept_tol('Macer verse', k), percent, source, kept(com, 'Macer verse', k),
                     kept(rep, 'Macer verse', k))

    def lowest(run):
        return min(kept(run, 'Macer verse', k) for k in range(5))

    low_bin = min(range(5), key=lambda k: kept(own, 'Macer verse', k))
    target_low = re.search(r'lowest bin (\d+%)', line)[1]
    checks.drawn('F122 lowest Macer bin', target_low, lowest(own), kept_tol('Macer verse', low_bin),
                 percent, source, lowest(com), lowest(rep))

    def voynich(run):
        return [(kept(run, t, k), t, k) for t in ('Voynich A', 'Voynich B') for k in range(5)]

    low, high = re.search(r'\((\d+)-(\d+)%\)', line).groups()
    for label, target, pick in (('low', low, min), ('high', high, max)):
        at = pick(voynich(rep))
        checks.drawn(f'F122 Voynich bins, {label} end', target + '%', pick(voynich(own))[0],
                     kept_tol(at[1], at[2]), percent, source, pick(voynich(com))[0], at[0])

    def passes_125(run):
        return 'pass' if lowest(run) <= 60 else 'fail'

    checks.exact('F122 Macer control (some bin <= 60%)', 'fail', passes_125(own), str, source,
                 passes_125(com), passes_125(rep))

    n, line = found['F123']
    source = f'findings.csv:{n}'
    hymn = re.search(r'hymns (\d\.\d)% vs (\d\.\d)%', line).groups()
    opening('F123 hymns real', 'Latin hymns', 'real', hymn[0] + '%', source)
    opening('F123 hymns shuffled', 'Latin hymns', 'shuffled', hymn[1] + '%', source)
    opening('F123 hymns ratio', 'Latin hymns', 'ratio', re.search(r'([\d.]+)x \(p', line)[1], source)
    opening('F123 hymns p', 'Latin hymns', 'p', '0' + re.search(r'\(p (\.\d+)\)', line)[1]
            if '(p .' in line else re.search(r'\(p (0\.\d+)\)', line)[1], source)
    opening('F123 Dante ratio', 'Dante verse', 'ratio', re.search(r'Dante (0\.\d+)x', line)[1],
            source)
    for text in ('A', 'B'):
        real, shuffled, q = re.search(
            rf'{text} (\d\.\d)% vs (\d\.\d)% \((0\.\d+)x\)', line).groups()
        opening(f'F123 Voynich {text} real', f'Voynich {text}', 'real', real + '%', source)
        opening(f'F123 Voynich {text} shuffled', f'Voynich {text}', 'shuffled', shuffled + '%',
                source)
        opening(f'F123 Voynich {text} ratio', f'Voynich {text}', 'ratio', q, source)

    def passes_126(run):
        o = run['t126']['Latin hymns']
        return 'pass' if o['ratio'] >= 1.5 and o['p'] < 0.01 else 'fail'

    checks.exact('F123 hymn control (>= 1.5x, p < .01)', 'fail', passes_126(own), str, source,
                 passes_126(com), passes_126(rep))

    def replay_match(row):
        target, got = row[1], row[7]
        if target[0] not in '0123456789':
            return target == got
        places = len(target.rstrip('%x').partition('.')[2])
        return abs(float(got.rstrip('%x').replace(',', '')) -
                   float(target.rstrip('%x').replace(',', ''))) <= 0.5 * 10 ** -places + 1e-9

    for row in checks.rows:
        row.append('yes' if replay_match(row) else 'no')

    with (out / 'checks.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['name', 'T125', 'recount', 'tolerance', 'pass', 'source', 'committed_loader',
                    'seeded_replay',
                    'replay_exact'])
        w.writerows(checks.rows)

    def effect(run):
        parts = []
        for text in TEXTS:
            now = [f'{kept(run, text, k):.0f}' for k in range(5)]
            was = [f'{kept(own, text, k):.0f}' for k in range(5)]
            sizes = sum(count(run, text, k) != count(own, text, k) for k in range(5))
            if now != was or sizes:
                parts.append(f'{text} kept {"/".join(was)} to {"/".join(now)}, '
                             f'{sizes} of 5 pair counts differ')
        for text in ('Latin hymns', 'Dante verse', 'Voynich A', 'Voynich B'):
            def show(r):
                o = r['t126'][text]
                return (f'{100 * o["real"]:.1f}% vs {100 * o["shuffled"]:.1f}%, '
                        f'{o["ratio"]:.2f}x, p {o["p"]:.3f}')
            if show(run) != show(own):
                parts.append(f'{text} {show(own)} to {show(run)}')
        if not parts:
            parts.append('no printed value changes')
        parts.append(f'calls: Macer {passes_125(run)}, hymns {passes_126(run)}')
        return '; '.join(parts)

    with (out / 'unstated.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['id', 'reviewed convention', 'code', 'other choice tried', 'effect'])
        for name, run in d['toggles'].items():
            key, other = name.split(' ', 1)
            w.writerow([key, *STEPS[key], other, effect(run)])
        for key, step, where in SAME:
            w.writerow([key, step, where, 'none; the plan took the same step', 'none'])

    failed = [r for r in checks.rows if r[4] != 'yes']
    exact = sum(r[8] == 'yes' for r in checks.rows)
    print(f'{len(checks.rows)} checks, {len(failed)} fail, {exact} exact in the seeded replay')
    for r in failed:
        print('FAIL', r)


if __name__ == '__main__':
    main()
