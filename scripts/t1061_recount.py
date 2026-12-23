"""Independent paired page intervals for doubtful space frequencies."""
import argparse
from collections import defaultdict
import csv
from itertools import combinations
import io
import json
from pathlib import Path
import os
from random import Random
import re
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results'/'t1061'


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


def role(first, last):
    return ('middle', 'first', 'final', 'single')[int(first) + 2*int(last)]


def grouped(records):
    nwords = median(row[0] for row in records)
    return [(gaps, marks, position if n >= nwords else 'short')
            for n, gaps, marks, position in records]


def expectation(n, marks, target):
    return target*marks/n


def quantile(ordered, p):
    ix = p*(len(ordered)-1)
    j = int(ix)
    return ordered[j] + (ix-j)*(ordered[min(j+1, len(ordered)-1)]-ordered[j])


def paired(pages, indices, mutate=False):
    fa, fe, ma, me = zip(*pages)
    measures = [[], [], []]
    for draw in indices:
        a = b = c = d = 0
        for j in draw:
            k = len(pages)-1-j if mutate else j
            a += fa[j]
            b += fe[j]
            c += ma[k]
            d += me[k]
        if not b or not d:
            continue
        measures[0].append(a/b)
        measures[1].append(c/d)
        measures[2].append(a/b-c/d)
    intervals = []
    for values in measures:
        values.sort()
        intervals.append((quantile(values, .025), quantile(values, .975)))
    return intervals, len(indices)-len(measures[2])


def toy(mutate):
    inventory = [(2, 1, 0, 'middle'), (3, 2, 0, 'final'), (4, 3, 1, 'single')]
    places = list(combinations(range(4), 2))
    mean = sum(len(set(choice) & {0}) for choice in places)/len(places)
    # On either page the first rate exceeds the second by exactly one.
    fixed = [(1, 1, 0, 1), (3, 1, 2, 1)]
    bounds, omitted = paired(fixed, [(0, 0), (0, 1), (1, 0), (1, 1)], mutate)
    tests = {
        'positions': [role(i == 0, i == n-1) for n in (1, 3) for i in range(n)]
                     == ['single', 'first', 'middle', 'final'],
        'median tie': [r[2] for r in grouped(inventory)] == ['short', 'final', 'single'],
        'expectation': mean == expectation(4, 2, 1) == .5,
        'pairing': bounds[2] == (1., 1.) and omitted == 0,
        'adjacent gaps': parse('a,b.?.c.d') == (5, 2, 1),
    }
    failed = [name for name in tests if not tests[name]]
    if failed:
        raise SystemExit('Toy failed: '+str(failed))
    return [('check', 'status')] + [(k, 'pass') for k in tests]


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
    rows = {key: (*info, role(first[i], first[i+1])) for i, (key, _, _, info) in enumerate(loci)}
    if len(rows) != len(loci):
        raise ValueError('Duplicate paragraph key')
    return rows


def inputs():
    dl = Path(os.environ['DATA'])/'ivtff'
    table = json.loads((ROOT/'results/t442/t442b_tables.json').read_text())['GC']
    frame = records(dl/'ZL3b-n.txt', None)
    for name, rows in [('ZL', frame), ('GC', records(dl/'GC2a-n.txt', table))]:
        pages = defaultdict(list)
        for key in frame:
            if key in rows and rows[key][1]:
                pages[key[0]].append(rows[key])
        ordered = [grouped(rec) for page, rec in sorted(pages.items())]
        yield name, ordered


def selection(pages):
    rng = Random(746)
    return [rng.choices(range(len(pages)), k=len(pages)) for _ in range(2000)]


def margins(page):
    return (sum(row[0] for row in page), sum(row[1] for row in page),
            sum(g for g, _, k in page if k == 'final'),
            sum(g for g, _, k in page if k == 'middle'))


def synth(rng, info, factor):
    n, m, nf, nm = info
    chosen = rng.sample(range(n), m)
    f = sum(j < nf for j in chosen)
    h = sum(nf <= j < nf+nm for j in chosen)
    rate = m/n
    p = min(1., (factor-1)*rate/(1-rate)) if m < n else 0.
    extra = sum(rng.random() < p for _ in range(nf-f))
    return f+extra, expectation(n, m+extra, nf), h, expectation(n, m+extra, nm)


def controls(verify):
    trials = [('reading', 'factor', 'index', 'low', 'high', 'omitted', 'called')]
    summary = [('reading', 'pages', 'final_gaps', 'final_marks', 'raised', 'plain', 'pass')]
    passed = True
    for name, pages in inputs():
        info = list(map(margins, pages))
        gaps = sum(x[2] for x in info)
        marks = sum(m for page in pages for _, m, k in page if k == 'final')
        if (gaps, marks) != {'ZL': (752, 90), 'GC': (1216, 133)}[name]:
            raise SystemExit(f'Inventory error {name}: {gaps} gaps, {marks} marks')
        draws = selection(pages)
        rng = Random(746)
        stats = []
        for factor in (1.3, 1.):
            hits = 0
            for k in range(20):
                generated = [synth(rng, item, factor) for item in info]
                bounds, omitted = paired(generated, draws)
                lo, hi = bounds[2]
                hits += lo > 0
                trials.append((name, factor, k, f'{lo:.10f}', f'{hi:.10f}', omitted, int(lo > 0)))
            stats.append(hits)
        passed &= stats[0] >= 16
        summary.append((name, len(pages), gaps, marks, *stats, int(stats[0] >= 16)))
        print(summary[-1], flush=True)
    emit('trials', trials, verify)
    emit('controls', summary, verify)
    if not passed:
        raise SystemExit('Failed gate. Stop before measurement.')


def score(verify):
    with (OUT/'controls.csv').open(newline='') as f:
        gates = {row['reading']: row for row in csv.DictReader(f)}
    if set(gates) != {'ZL', 'GC'} or any(int(g['raised']) < 16 for g in gates.values()):
        raise SystemExit('Missing or failed controls')
    targets = {'ZL': (16, 0, 90, 1438, 1.447, 1.078, .369, .070, .669),
               'GC': (17, 0, 133, 1190, 1.434, 1.107, .327, .095, .593)}
    fields = ('raised', 'plain', 'final_marks', 'middle_marks', 'final_ratio', 'middle_ratio',
              'difference', 'low', 'high')
    table = [('reading', 'group', 'marks', 'expected', 'ratio_or_difference', 'low', 'high', 'omitted')]
    checks = [('reading', 'check', 'expected', 'observed', 'tolerance', 'match')]
    intervals = []
    for name, pages in inputs():
        gate = gates[name]
        terms = []
        for page in pages:
            n, m, nf, nm = margins(page)
            a, b = (sum(v for _, v, k in page if k == key) for key in ('final', 'middle'))
            terms.append((a, expectation(n, m, nf), b, expectation(n, m, nm)))
        bounds, invalid = paired(terms, selection(pages))
        intervals.append(bounds)
        final, ef, middle, em = map(sum, zip(*terms))
        rf, rm = final/ef, middle/em
        values = (int(gate['raised']), int(gate['plain']), final, middle, rf, rm, rf-rm, *bounds[2])
        for j, (key, want, actual) in enumerate(zip(fields, targets[name], values)):
            tol = 0 if j < 4 else .0005
            checks.append((name, key, want, actual, tol, int(abs(want-actual) <= tol)))
        for i, (label, marks, mean, est) in enumerate([
                ('final', final, f'{ef:.9f}', rf), ('middle', middle, f'{em:.9f}', rm),
                ('difference', '', '', rf-rm)]):
            table.append((name, label, marks, mean, f'{est:.9f}', *(f'{x:.9f}' for x in bounds[i]), invalid))
            print(table[-1])
    if all(b[2][0] > 0 for b in intervals):
        result = 'final-specific'
    elif all(b[2][0] <= 0 <= b[2][1] and b[1][0] > 1 for b in intervals):
        result = 'length-general'
    else:
        result = 'mixed'
    checks.append(('both', 'decision', 'final-specific', result, '', int(result == 'final-specific')))
    emit('estimates', table, verify)
    emit('checks', checks, verify)
    if len(checks) != 20 or not all(r[-1] for r in checks[1:]):
        raise SystemExit('Recount mismatch. See checks.csv')
    print('Supported')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('step', choices=('toy', 'controls', 'score', 'all'), nargs='?', default='all')
    p.add_argument('--verify', action='store_true')
    p.add_argument('--mutate', action='store_true')
    args = p.parse_args()
    emit('toy', toy(args.mutate), True)
    if args.step in ('controls', 'all'):
        controls(args.verify)
    if args.step in ('score', 'all'):
        score(args.verify)


if __name__ == '__main__':
    main()
