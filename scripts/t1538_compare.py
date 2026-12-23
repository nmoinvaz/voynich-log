"""Usage: t1538_compare.py ZL3b RUNDIR OUTDIR

Judge the recount against results/t560 and write checks.csv and exact.txt."""
import csv
import io
import json
import math
import random
import re
import sys
from operator import mul
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1538_parse as P

ROOT = Path(__file__).resolve().parent.parent
T560 = ROOT / 'results' / 't560'


def table(name, pattern):
    """(line number, match) for every line of a T560 file that matches."""
    text = (T560 / name).read_text(encoding='utf-8').split('\n')
    found = [(n, m) for n, line in enumerate(text, 1) for m in [re.search(pattern, line)] if m]
    assert found, (name, pattern)
    return [(f'results/t560/{name}:{n}', m) for n, m in found]


def se(p, n):
    return math.sqrt(p * (1 - p) / n)


def tolerance(logged, logged_n, own, own_n):
    if logged in (0.0, 1.0) or own in (0.0, 1.0):
        pbar = (round(logged * logged_n) + round(own * own_n) + 1) / (logged_n + own_n + 2)
        a, b = se(pbar, logged_n), se(pbar, own_n)
    else:
        a, b = se(logged, logged_n), se(own, own_n)
    return 4 * math.hypot(a, b) + 0.0005


class Checks:
    def __init__(self):
        self.rows = []

    def add(self, gate, reader, at, item, logged, own, tol, ok):
        self.rows.append([gate, reader, at, item, logged, own, tol, 'pass' if ok else 'FAIL'])

    def exact(self, gate, reader, at, item, logged, own):
        self.add(gate, reader, at, item, logged, own, 'exact', logged == own)

    def drawn(self, gate, reader, at, item, logged, logged_n, cell, key='share'):
        own, own_n = cell[key], cell['files']
        tol = tolerance(logged, logged_n, own, own_n)
        self.add(gate, reader, at, item, f'{logged:.3f}', f'{own:.4f}', f'{tol:.4f}',
                 abs(own - logged) <= tol)


def null_sd(zl):
    """counts.md null sd on arm R1-P: the logged pure-Python stream replayed, and the exact value."""
    pages, meta, _, ring_lines = P.load(zl, skip_marks='/')
    runs = P.arms(pages, meta, ring_lines)['R1-P']
    cs = []
    for r in runs:
        ix = [i for i, l in enumerate(r) if l['len'] is not None]
        if len(ix) < 3:
            continue
        a, b = (midranks([r[i]['len'] for i in ix]), midranks(ix))
        a, b = ([x - sum(v) / len(v) for x in v] for v in (a, b))
        sa, sb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
        cs.append((a, b, len(ix) / (sa * sb) if sa > 0 and sb > 0 else 0.0, len(ix)))
    den = sum(c[3] for c in cs)
    exact = math.sqrt(sum(n * n / (n - 1) for _, _, w, n in cs if w)) / den
    rnd, total = random.Random(1), 0.0
    for _ in range(4000):
        t = 0.0
        for a, b, w, _ in cs:
            if w:
                rnd.shuffle(a)
                t += w * sum(map(mul, a, b))
        total += (t / den) ** 2
    return math.sqrt(total / 4000), exact, len(runs), sum(map(len, runs))


def midranks(x):
    s = sorted(x)
    return [s.index(v) + (s.count(v) + 1) / 2 for v in x]


def main(zl, rundir, out):
    out = Path(out)
    own = json.loads((Path(rundir) / 'power.json').read_text(encoding='utf-8'))
    c = Checks()
    counts = {}
    for reader in ('logged', 'stated'):
        pages, meta, rg, ring_lines = P.load(zl, skip_marks='/' if reader == 'logged' else '')
        arms = P.arms(pages, meta, ring_lines)
        labels = [l for _, loci in pages for l in loci if l['type'].startswith('L')]
        inring = sum(l['line'] in ring_lines for l in labels)
        counts[reader] = {a: P.arm_row(r) for a, r in arms.items()}
        at, m = table('counts.md', r'Label loci .*: (\d+); in rings .*: (\d+); non-ring label loci: (\d+)')[0]
        for item, logged, got in zip(('label loci', 'in rings', 'non-ring'), map(int, m.groups()),
                                     (len(labels), inring, len(labels) - inring)):
            c.exact('D1', reader, at, item, logged, got)
        at, m = table('counts.md', r'^Rings: (\d+) ')[0]
        c.exact('D1', reader, at, 'rings', int(m[1]), len(rg))
        for l in labels:
            if reader == 'stated' and l['mark'] == '/':
                c.add('D1', reader, f"dl/ivtff/ZL3b-n.txt:{l['line']}", f"label locus {l['page']}.{l['num']}, "
                      'skipped by scripts/t495_decan_arcs.py:8', 'not read', 'read', 'exact', False)
        for at, m in table('counts.md', r'^\| (R\d-\w+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|'):
            c.exact('D2', reader, at, f'{m[1]} runs/labels/unreadable/pages/longest',
                    '/'.join(m.groups()[1:]), '/'.join(map(str, counts[reader][m[1]])))
        at, m = table('counts.md', r'power-tested\): (\d+) of (\d+): (.+)')[0]
        c.exact('D2', reader, at, 'arms with 150+ labels', m[3],
                ', '.join(a for a, r in counts[reader].items() if r[1] >= 150))

    deciding = {('full', 'R1-ALL', '0.5'), ('full', 'R1-ALL', '1'), ('full', 'R1-ALL', 'none'),
                ('confirm', 'R1-ALL', '0.5'), ('confirm', 'R1-ALL', 'none')}

    def gate(reader, stage, arm, name):
        return 'D3' if (stage, arm, name) in deciding else '-'

    for reader in ('logged', 'stated'):
        for at, m in table('screen.md', r'^\| (R\d-\w+) \| (\d+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|'):
            cell = own[reader]['screen'][m[1]]
            c.drawn('-', reader, at, f'screen {m[1]} +0.5', float(m[3]), 150, cell['0.5'])
            c.drawn('-', reader, at, f'screen {m[1]} false alarm', float(m[4]), 150, cell['none'])
            c.drawn('-', reader, at, f'screen {m[1]} p>.2', float(m[5]), 150, cell['none'], 'high_share')
        for at, m in table('full.md', r'^\| (R\d-\w+) \| \d+ \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|'):
            if m[1] not in own[reader]['full']:
                continue
            cell = own[reader]['full'][m[1]]
            for name, value in zip(('0.5', '1', 'step', 'none'), m.groups()[1:5]):
                c.drawn(gate(reader, 'full', m[1], name), reader, at, f'full {m[1]} {name}',
                        float(value), 400, cell[name])
            c.drawn('-', reader, at, f'full {m[1]} p>.2', float(m[6]), 400, cell['none'], 'high_share')
        conf = own[reader]['confirm']['R1-ALL']
        for label, name, key in ((r'planted \+0\.5 total', '0.5', 'share'), (r'planted \+1 total', '1', 'share'),
                                 (r'planted \+0\.5 per step', 'step', 'share'),
                                 (r'unplanted(?= \|)', 'none', 'share'), (r'unplanted p > \.2', 'none', 'high_share')):
            at, m = table('confirm.md', r'^\| ' + label + r'.*?\| ([\d.]+) \|')[0]
            c.drawn(gate(reader, 'confirm', 'R1-ALL', name) if key == 'share' else '-', reader, at,
                    f'confirm R1-ALL {name} {key}', float(m[1]), 400, conf[name], key)

        screen = own[reader]['screen']
        cells = [(f'{s} {a}', v) for s in ('screen', 'full', 'confirm') for a, v in own[reader][s].items()]
        passing = [k for k, v in cells if v['0.5']['share'] >= .9 and v['none']['share'] <= .02]
        c.add('D4', reader, 'results/t560/results.md:5', 'arms reaching .90 at +0.5 with false alarms <= .02',
              'none', ' '.join(passing) or 'none', 'bar', not passing)
        low = min(screen, key=lambda a: screen[a]['step']['share'])
        short = [a for a in screen if screen[a]['step']['share'] < .9]
        c.add('D5', reader, 'results/t560/plan.md:52', 'arms of 20 below .90 at +0.5 per step', 'none',
              ' '.join(short) or f"none (lowest {low} {screen[low]['step']['share']:.3f})", 'bar',
              not short and len(screen) == 20)

    full = own['logged']['full']
    top = max(full, key=lambda a: full[a]['0.5']['share'])
    hi, r1 = full[top]['0.5']['share'], full['R1-ALL']['0.5']['share']
    tol = 4 * math.hypot(se(hi, 400), se(r1, 400))
    c.add('D6', 'logged', 'results/t560/confirm.md:3', f'best arm {top} minus R1-ALL at +0.5',
          'R1-ALL', f'{hi - r1:.4f}', f'{tol:.4f}', hi - r1 <= tol)
    at, m = table('results.md', r'^Verdict: (\w+)')[0]
    for reader in ('logged', 'stated'):
        passed = [r[7] == 'pass' for r in c.rows if r[0] == 'D4' and r[1] == reader]
        c.exact('D7', reader, at, 'call', m[1], 'untestable' if all(passed) else 'testable')

    sd_replay, sd_exact, nruns, nlab = null_sd(zl)
    at, m = table('counts.md', r'T542\'s arm .*: (\d+) runs, (\d+) labels')[0]
    c.exact('-', 'logged', at, 'R1-P runs/labels against T542', f'{m[1]}/{m[2]}', f'{nruns}/{nlab}')
    at, m = table('counts.md', r'null sd \(pure python ([\d.]+) vs numpy ([\d.]+)')[0]
    c.exact('-', 'logged', at, 'null sd, pure-Python stream replayed', m[1], f'{sd_replay:.4f}')
    tol = 4 * math.sqrt(2) * sd_exact / math.sqrt(8000) + .00005
    c.add('-', 'logged', at, 'null sd, numpy stream against the exact value', m[2], f'{sd_exact:.6f}',
          f'{tol:.6f}', abs(float(m[2]) - sd_exact) <= tol)

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(['row', 'reader', 'target', 'item', 'logged', 'own', 'tolerance', 'result'])
    w.writerows(c.rows)
    (out / 'checks.csv').write_text(buf.getvalue(), encoding='utf-8', newline='\n')
    lines = [f'null_sd_replay={sd_replay:.6f}', f'null_sd_exact={sd_exact:.6f}',
             'false_alarm_exact_2000=%.6f' % (20 / 2001), 'false_alarm_exact_1000=%.6f' % (10 / 1001)]
    for reader in ('logged', 'stated'):
        rows = [r for r in c.rows if r[1] == reader]
        for g in ('D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', '-'):
            sub = [r for r in rows if r[0] == g]
            if sub:
                lines.append(f'{reader} {g}: {sum(r[7] == "pass" for r in sub)}/{len(sub)} pass')
    (out / 'exact.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main(*sys.argv[1:])
