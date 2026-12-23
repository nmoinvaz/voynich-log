"""Independent same-length mark exchanges on synthetic copies only."""
import argparse
from bisect import bisect_left
from collections import defaultdict
import csv
from fractions import Fraction
from itertools import combinations
import io
import json
from pathlib import Path
import os
from random import Random
import re
from statistics import fmean, median

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results'/'t1053'


def band(n):
    return bisect_left((4, 7, 10), n)


def parse(text, conversion=None):
    text = re.sub(r'\[([^]]*)\]', lambda m: m[1].split(':', 1)[0], text)
    text = re.sub(r'<[!@][^>]*>', '', text)
    text = re.sub(r'\{([^}]*)\}', r'\1', text)
    text = re.sub(r'<[-~]>', '\x01', text)
    text = re.sub(r'<[^>]*>|\s', '', text)
    words, before = [], []
    prev = 0
    for m in re.finditer(r'[^.,\x01]+', text):
        sep = text[prev:m.start()]
        before.append('-' if '\x01' in sep else sep[:1])
        word = m[0]
        if conversion is not None:
            word = ''.join(conversion.get(u, '?') for u in re.findall(r'@\d{3};|.', word))
        words.append(bool(re.fullmatch('[a-z]+', word)))
        prev = m.end()
    # All pieces linked by commas share the validity of the full group.
    start = 0
    for i in range(1, len(words)+1):
        if i == len(words) or before[i] != ',':
            words[start:i] = [all(words[start:i])]*(i-start)
            start = i
    marks = [before[i] == ',' for i in range(1, len(words))
             if before[i] in ('.', ',') and words[i-1] and words[i]]
    return len(words), len(marks), sum(marks)


def long_flags(entries):
    mid = median(n for n, gaps, _, _ in entries if gaps)
    return [bool(gaps and final and n >= mid) for n, gaps, _, final in entries]


def expected(n, marked, target):
    return marked*target/n


def distribute(rng, n, m, t, mutate=False):
    chosen = rng.sample(range(n), m)
    if mutate and chosen:
        chosen.pop()
    return sum(i < t for i in chosen)


def toy(mutate):
    slots = list(combinations(range(6), 2))
    exact = Fraction(sum(len(set(row) & {0, 1, 2}) for row in slots), len(slots))
    line = [(2, 1, 1, True), (4, 2, 0, True), (6, 3, 0, True),
            (9, 4, 0, False), (99, 0, 0, True)]
    tests = {
        'boundaries': list(map(band, (1, 4, 5, 7, 8, 10, 11))) == [0, 0, 1, 1, 2, 2, 3],
        'invalid chain': parse('a.b,c,?.d.e,f') == (7, 2, 1),
        'break': parse('a,b<~>c.<->d.e') == (5, 2, 1),
        'conversion': parse('1.2,3.1.2', {'1': 'a', '2': 'b'}) == (5, 1, 0),
        'even median': long_flags(line) == [False, False, True, False, False],
        'tie': long_flags(line[:3]) == [False, True, True],
        'finite expectation': exact == expected(6, 2, 3) == 1,
        'seeded conservation': distribute(Random(750), 7, 3, 7, mutate) == 3,
    }
    failed = [k for k in tests if not tests[k]]
    if failed:
        raise SystemExit('Toy failed: '+str(failed))
    return [('check', 'result')] + [(k, 'pass') for k in tests]


def emit(name, rows, verify):
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\n').writerows(rows)
    data = buf.getvalue().encode()
    path = OUT/(name+'.csv')
    if verify:
        if path.read_bytes() != data:
            raise SystemExit('Mismatch in '+name)
    else:
        path.write_bytes(data)


def records(path, conversion):
    loci = []
    locator = re.compile(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)P\w?>\s*(.*)')
    with path.open(encoding='utf-8') as source:
        for raw in source:
            m = locator.match(raw)
            if m:
                page, num, marker, text = m.groups()
                loci.append(((page, int(num)), marker == '@' or '<%>' in text,
                             '<$>' in text, parse(text, conversion)))
    first = [i == 0 or key[0] != loci[i-1][0][0] or begins or loci[i-1][2]
             for i, (key, begins, _, _) in enumerate(loci)] + [True]
    rows = {key: (*info, first[i+1] and not first[i]) for i, (key, _, _, info) in enumerate(loci)}
    if len(rows) != len(loci):
        raise ValueError('Duplicate paragraph key')
    return rows


def strata(rows, frame):
    pages = defaultdict(list)
    for key in frame:
        if key in rows and rows[key][1]:
            pages[key[0]].append(rows[key])
    grouped = []
    gap_total = mark_total = movable = 0
    for page, records_here in sorted(pages.items()):
        cells = defaultdict(lambda: [0, 0, 0])
        for (_, gaps, marks, _), chosen in zip(records_here, long_flags(records_here)):
            x = cells[band(gaps)]
            x[0] += gaps
            x[1] += marks
            if chosen:
                gap_total += gaps
                mark_total += marks
                x[2] += gaps
        grouped.append([tuple(x) for _, x in sorted(cells.items())])
        movable += sum(t for n, m, t in cells.values() if t < n and 0 < m < n)
    return grouped, gap_total, mark_total, movable


def simulate(pages, rng, factor):
    # Only stratum totals and target sizes reach this function.
    outcomes, means = [], []
    for cells in pages:
        hits = total = 0
        for n, marked, target in cells:
            placed = distribute(rng, n, marked, target)
            r = marked/n
            chance = min(1., (factor-1)*r/(1-r)) if marked < n else 0.
            added = sum(rng.random() < chance for _ in range(target-placed))
            hits += placed+added
            total += expected(n, marked+added, target)
        outcomes.append(hits)
        means.append(total)
    return outcomes, means


def interval(synthetic, draws):
    hits, means = synthetic
    distribution = []
    for draw in draws:
        denom = sum(means[i] for i in draw)
        if denom:
            distribution.append(sum(hits[i] for i in draw)/denom)
    distribution.sort()
    j = (len(distribution)-1)*.025
    i = int(j)
    low = distribution[i]+(j-i)*(distribution[i+1]-distribution[i])
    return sum(hits)/sum(means), low


def recount(verify):
    dl = Path(os.environ['DATA'])/'ivtff'
    mapping = json.loads((ROOT/'results/t442/t442b_tables.json').read_text())['GC']
    zl = records(dl/'ZL3b-n.txt', None)
    gc = records(dl/'GC2a-n.txt', mapping)
    checks = [('reading', 'check', 'expected', 'observed', 'status')]
    details = [('reading', 'factor', 'index', 'synthetic_ratio', 'lower', 'detected')]
    summary = [('reading', 'pages', 'gaps', 'marks', 'movable', 'factor', 'mean_synthetic_ratio',
                'detected', 'copies', 'gate')]
    for name, source, expect in [('ZL', zl, (752, 90)), ('GC', gc, (1216, 133))]:
        def check(field, want, got):
            checks.append((name, field, want, got, 'pass' if want == got else 'fail'))
        pages, gaps, marks, movable = strata(source, zl)
        check('long-final gaps', expect[0], gaps)
        check('long-final marks', expect[1], marks)
        if (gaps, marks) != expect:
            print(name, gaps, marks, 'frame mismatch')
            continue
        boot = Random(750)
        draws = [boot.choices(range(len(pages)), k=len(pages)) for _ in range(2000)]
        rng = Random(750)
        for factor in (1.3, 1.0):
            ratios = []
            detected = 0
            for k in range(20):
                ratio, low = interval(simulate(pages, rng, factor), draws)
                ratios.append(ratio)
                detected += low > 1
                details.append((name, factor, k, f'{ratio:.10f}', f'{low:.10f}', int(low > 1)))
            call = 'descriptive'
            if factor > 1:
                call = 'pass' if detected >= 16 else 'untestable'
                check('positive calls', 14, detected)
                check('gate', 'untestable', call)
            summary.append((name, len(pages), gaps, marks, movable, factor,
                            f'{fmean(ratios):.9f}', detected, len(ratios), call))
            print(summary[-1], flush=True)
    emit('controls', summary, verify)
    emit('copies', details, verify)
    emit('checks', checks, verify)
    if len(checks[1:]) != 8 or any(row[-1] != 'pass' for row in checks[1:]):
        raise SystemExit('Recount mismatch. See checks.csv')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--toy', action='store_true')
    p.add_argument('--verify', action='store_true')
    p.add_argument('--mutate', action='store_true')
    args = p.parse_args()
    emit('toy', toy(args.mutate), True)
    if not args.toy:
        recount(args.verify)
