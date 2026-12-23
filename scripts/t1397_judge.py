"""Judge T193 and T194 under the reviewed code's convention, with this recount's own code.

usage: python3.14 -I -B scripts/t1397_judge.py <ZL3b-n.txt> <outdir>
"""
import collections
import csv
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1397_recount as blind  # noqa: E402

GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
REPORT = 'results/t193_200.md'


def load(path, braces='keep', nonaz='drop'):
    """paragraph-text lines as (language, page, words as glyph lists, starts, ends, number)"""
    lang, out = {}, []
    with open(path, encoding='utf-8') as f:
        for number, raw in enumerate(f, 1):
            head = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
            if head:
                lang[head[1]] = head[2]
                continue
            m = re.match(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)', raw)
            if not m:
                continue
            text = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[3]).replace('<->', '.')
            starts, ends = '<%>' in text or m[2] == '@', '<$>' in text
            text = re.sub(r'<[^>]*>', '', text)
            text = re.sub(r'\{([^}]*)\}', r'\1' if braces == 'keep' else '', text).replace(',', '.')
            words = [GLYPH.findall(w) for w in text.strip().split('.')
                     if w and (nonaz == 'keep' or re.fullmatch('[a-z]+', w))]
            words = [w for w in words if w]
            if words:
                out.append((lang.get(m[1]), m[1], words, starts, ends, number))
    return out


def letters(lines):
    return [(a, b, [list(''.join(w)) for w in words], c, d, e) for a, b, words, c, d, e in lines]


def t193(lines, forms='prefix', longest=6, floor=20):
    final = [ln[2][-1] for ln in lines]
    mid = [w for ln in lines for w in ln[2][:-1]]
    after = collections.defaultdict(collections.Counter)
    for w in mid:
        if forms == 'prefix':
            for k in range(1, len(w)):
                after[tuple(w[:k])][''.join(w[k:])] += 1
        else:
            cut = len(w) - (1 if not ''.join(w).endswith('iin') else 3)
            if cut > 0:
                after[tuple(w[:cut])][''.join(w[cut:])] += 1
    ms = [tuple(w[:-1]) for w in final if len(w) >= 2 and w[-1] == 'm']
    others = [tuple(w[:-1]) for w in final if len(w) >= 2 and w[-1] != 'm']

    def share(stems):
        iin = total = 0
        for stem in stems:
            for ending, n in after.get(stem, {}).items():
                if longest is None or len(ending) <= longest:
                    total += n
                    iin += n * (ending == 'iin')
        return (iin / total if total else None), total

    rows, a_sum, b_sum, used = [], 0, 0, 0
    for g, n in collections.Counter(s[-1] for s in ms).most_common():
        a, na = share([s for s in ms if s[-1] == g])
        b, nb = share([s for s in others if s[-1] == g])
        if a is None or b is None or min(na, nb) < floor:
            continue
        rows.append((g, n, a, b, na, nb))
        a_sum += n * a
        b_sum += n * b
        used += n
    return rows, (a_sum - b_sum) / used


def paragraphs(lines, language, marks='code'):
    out, page, number = [], None, 0
    for lang, pg, words, starts, ends, line in lines:
        if lang != language:
            continue
        if not out or pg != page or (marks == 'code' and starts) or (marks == 'tags' and number):
            out.append([])
            number = 0
        out[-1].append((words, line, ends))
        number = ends
        page = pg
    return out


def t194(lines, marks='code', least=2):
    cases = {}
    for language in 'AB':
        cases[language] = []
        for para in paragraphs(lines, language, marks):
            body = para[:-1] if marks == 'code' else [ln for ln in para if not ln[2]]
            for i, (words, line, _) in enumerate(body):
                if len(words) < 2 or words[-1][-1] != 'm':
                    continue
                rest = [sum(len(w) for w in other[0][:-1])
                        for j, other in enumerate(body) if j != i and len(other[0]) >= least]
                if rest:
                    cases[language].append(
                        (sum(len(w) for w in words[:-1]), sum(rest) / len(rest), line))
    return cases


def reviewed_flip(diffs, draws=2000, seed=1):
    rng = random.Random(seed)
    real = sum(diffs) / len(diffs)
    hits = sum(abs(sum(d * rng.choice((1, -1)) for d in diffs) / len(diffs)) >= abs(real)
               for _ in range(draws))
    return (1 + hits) / (draws + 1)


def measure(lines, **kw):
    """every compared number as printed text, keyed by name"""
    t193_kw = {k: v for k, v in kw.items() if k in ('forms', 'longest', 'floor')}
    t194_kw = {k: v for k, v in kw.items() if k in ('marks', 'least')}
    out = {}
    rows, weighted = t193(lines, **t193_kw)
    out['t193.rows'] = ' '.join(r[0] for r in rows)
    for g, n, a, b, _, _ in rows:
        out[f't193.{g}.m_stems'] = str(n)
        out[f't193.{g}.share_m'] = f'{100 * a:.1f}'
        out[f't193.{g}.share_other'] = f'{100 * b:.1f}'
        out[f't193.{g}.difference'] = signed(a - b)
    out['t193.weighted'] = signed(weighted)
    for language, case in t194(lines, **t194_kw).items():
        n, x, m, rel = blind.summary(case, 'ratio-of-means')
        p, hits = blind.sign_flip([a - b for a, b, _ in case], 'two', blind.DRAWS)
        out[f't194.{language}.lines'] = str(n)
        out[f't194.{language}.before'] = f'{x:.1f}'
        out[f't194.{language}.others'] = f'{m:.1f}'
        out[f't194.{language}.change'] = signed(rel)
        out[f't194.{language}.p'] = f'{p:.5f}'
    return out


def signed(v):
    return f'{100 * v:+.1f}'


def report_targets(path):
    """compared numbers of the two report sections, with their line numbers"""
    out, section = {}, None
    with open(path, encoding='utf-8') as f:
        for number, raw in enumerate(f, 1):
            if raw.startswith('## '):
                section = raw[3:7]
            cells = [c.strip().rstrip('%') for c in raw.strip().strip('|').split('|')]
            where = f'{REPORT}:{number}'
            if section == 'T193' and len(cells) == 5 and cells[1].isdigit():
                for name, value in zip(('m_stems', 'share_m', 'share_other', 'difference'), cells[1:]):
                    out[f't193.{cells[0]}.{name}'] = (value, where)
            if section == 'T193' and raw.startswith('Weighted'):
                out['t193.weighted'] = (raw.split()[-1].rstrip('.%'), where)
            if section == 'T194' and len(cells) == 6 and cells[1].isdigit():
                for name, value in zip(('lines', 'before', 'others', 'change', 'p'), cells[1:]):
                    out[f't194.{cells[0]}.{name}'] = (value, where)
    return out


def draw_check(target, own):
    p, q = float(target), float(own)
    n_t, n_o = 2000, blind.DRAWS
    edge = lambda v, n: v <= 1 / (n + 1) or v >= 1
    if edge(p, n_t) or edge(q, n_o):
        pbar = (p * n_t + q * n_o + 1) / (n_t + n_o + 2)
        se_t, se_o = (math.sqrt(pbar * (1 - pbar) / n) for n in (n_t, n_o))
    else:
        se_o = math.sqrt(q * (1 - q) / n_o)
        se_t = se_o * math.sqrt(n_o / n_t)
    tol = 4 * math.hypot(se_t, se_o) + 0.5 * 10 ** -len(target.split('.')[1])
    return tol, abs(p - q) <= tol


DECIDING = {'t193.a.share_m', 't193.a.share_other', 't193.weighted',
            't194.A.change', 't194.A.p', 't194.B.change', 't194.B.p'}


def ledger_targets(path):
    """numbers printed in the two findings rows, keyed to the recounted name they should equal"""
    printed = {
        'F195,': [('t193.a.share_m', '33.6'), ('t193.a.share_other', '36.1'),
                  ('t193.weighted', '-1.8')],
        'F196,': [('t194.A.change', '+2.4'), ('t194.A.p', '0.065'), ('t194.B.change', '-0.5'),
                  ('t194.B.p', '0.37'), ('t194.B.lines', '383'),
                  ('kept.t194.B.lines', '386'), ('kept.t194.B.p', '0.18')],
    }
    out = {}
    with open(path, encoding='utf-8') as f:
        for number, raw in enumerate(f, 1):
            for finding, values in printed.items():
                if raw.startswith(finding):
                    for name, value in values:
                        assert value.lstrip('+0') in raw, (finding, value)
                        out[f'{finding[:-1]}:{name}'] = (value, f'findings.csv:{number}')
    return out


def checks(path, targets, kept, deleted, first, outdir):
    with open(f'{outdir}/checks.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['name', 'logged', 'recount', 'tolerance', 'pass', 'deciding',
                    'recount_braces_deleted', 'blind', 'target_at'])
        for label, (value, where) in targets.items():
            name = label.split(':')[-1]
            own = kept.get(name, '')
            if name.endswith('.p'):
                tol, ok = draw_check(value, own)
                tol = f'{tol:.5f}'
            else:
                tol = 'exact'
                number = lambda s: float(s.replace('+', ''))
                ok = own != '' and number(own) == number(value)
            deciding = name in DECIDING
            w.writerow([label, value, own, tol, 'yes' if ok else 'no',
                        'yes' if deciding else 'no', deleted.get(name, ''),
                        first.get(name, ''), where])
        extra = sorted(k for k in set(kept) - set(targets) - {'t193.rows'}
                       if not k.startswith('kept.'))
        for name in extra:
            w.writerow([name, '', kept[name], 'none', 'no', 'no', deleted.get(name, ''), '', ''])
    print('rows', len(targets), 'unprinted', extra)


def blind_values(outdir):
    out = {}
    with open(f'{outdir}/t193_counts.csv') as f:
        for r in csv.DictReader(f):
            if r['stem_ends_in'] == 'weighted':
                out['t193.weighted'] = f"{float(r['difference_pct']):+.1f}"
                continue
            out[f"t193.{r['stem_ends_in']}.m_stems"] = r['m_stems']
            for name, col in (('share_m', 'share_m_pct'), ('share_other', 'share_other_pct'),
                              ('difference', 'difference_pct')):
                if r[col]:
                    out[f"t193.{r['stem_ends_in']}.{name}"] = f'{float(r[col]):.1f}'
    with open(f'{outdir}/t194_counts.csv') as f:
        for r in csv.DictReader(f):
            k = f"t194.{r['language']}."
            out.update({k + 'lines': r['lines'], k + 'before': f"{float(r['before']):.1f}",
                        k + 'others': f"{float(r['others']):.1f}",
                        k + 'change': f"{float(r['change_pct']):+.1f}", k + 'p': r['p']})
    return out


def unstated(path, lines, base, outdir):
    steps = [
        ('glyph unit', 'scripts/vx.py TOK; scripts/t130_133.py:20', 'one EVA letter',
         'ch sh cth ckh cph cfh count as one', measure(letters(lines))),
        ('forms of a stem', 'scripts/t193_200.py:21-22', 'mid-line words with the same stem',
         'every longer mid-line word that starts with the stem', measure(lines, forms='same')),
        ('ending length', 'scripts/t193_200.py:25', 'no limit', 'endings of 1 to 6 letters',
         measure(lines, longest=None)),
        ('small groups', 'scripts/t193_200.py:32', 'left out only with no share',
         'left out under 20 mid-line forms on either side', measure(lines, floor=0)),
        ('paragraph marks', 'scripts/t130_133.py:18; scripts/t156_161.py:17; scripts/t193_200.py:42',
         '<%> to <$> ; final = the <$> line',
         'starts at <%> or an @ locus or a new page; final = last line of the group',
         measure(lines, marks='tags')),
        ('one-word other lines', 'scripts/t193_200.py:45', 'counted with 0 glyphs', 'left out',
         measure(lines, least=1)),
        ('non a-z words', 'scripts/t130_133.py:20', 'dropped (F196 states it)', 'dropped',
         measure(load(path, nonaz='keep'))),
    ]
    with open(f'{outdir}/unstated.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['step', 'reviewed_at', 'blind_reading', 'reviewed_convention',
                    'effect_of_reverting_this_step_alone'])
        for step, where, mine, theirs, got in steps:
            moved = [f'{k} {base[k]} -> {got.get(k, "absent")}' for k in base
                     if k != 't193.rows' and got.get(k) != base[k]]
            moved += [f'{k} new {got[k]}' for k in got if k not in base]
            w.writerow([step, where, mine, theirs, '; '.join(moved) or 'none'])
        w.writerow(['sign-flip test', 'scripts/t193_200.py:48-49', 'two-sided, 100000 draws, seed 1397',
                    'two-sided, 2000 draws, seed 1', 'none on the calls; see replay.csv'])


def main(path, outdir):
    lines = load(path)
    kept = measure(lines)
    deleted = measure(load(path, braces='drop'))
    root = Path(__file__).parent.parent
    targets = report_targets(root / REPORT)
    targets.update(ledger_targets(root / 'findings.csv'))
    with_all = measure(load(path, nonaz='keep'))
    for name in ('t194.B.lines', 't194.B.p'):
        kept['kept.' + name] = with_all[name]
        deleted['kept.' + name] = measure(load(path, braces='drop', nonaz='keep'))[name]
    checks(path, targets, kept, deleted, blind_values(outdir), outdir)
    unstated(path, lines, {k: v for k, v in kept.items() if not k.startswith('kept.')}, outdir)
    with open(f'{outdir}/replay.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['loader', 'language', 'lines', 'p_2000_draws_seed_1'])
        for label, kw in (('braces kept', {}), ('braces deleted', {'braces': 'drop'}),
                          ('non a-z kept', {'nonaz': 'keep'})):
            for language, case in t194(load(path, **kw)).items():
                p = reviewed_flip([a - b for a, b, _ in case])
                w.writerow([label, language, len(case), f'{p:.4f}'])


if __name__ == '__main__':
    main(*sys.argv[1:3])
