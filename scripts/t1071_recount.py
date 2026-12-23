"""Independent synthetic gate for paragraph-final line endings."""
import argparse
import csv
from fractions import Fraction
import io
import math
import os
from pathlib import Path
from random import Random
import re
from statistics import median

OUT = Path(__file__).resolve().parents[1] / 'results' / 't1071'
LINE = re.compile(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&/!]?)P\w?>\s*(.*)')
HEADER = re.compile(r'<(f\d+[rv]\d?)>\s*<!(.*)>')
ONE = re.compile(r'c[tkpf]h|[cs]h|[a-z]')


def parse_words(text):
    text = re.sub(r'\[([^]]*)\]', lambda m: m[1].partition(':')[0], text)
    text = re.sub(r'<[!@][^>]*>', '', text)
    text = re.sub(r'\{([^}]*)\}', r'\1', text)
    text = re.sub(r'<[-~]>', '.', text)
    text = re.sub(r'<[^>]*>|\s', '', text)
    return [w for w in re.split('[.,]+', text) if w]


def parse_pages(lines):
    languages, pages = {}, {}
    previous, ended = '', True
    for raw in lines:
        header = HEADER.match(raw)
        if header:
            tag = re.search(r'\$L=(\w+)', header[2])
            languages[header[1]] = tag[1] if tag else ''
            continue
        match = LINE.match(raw)
        if not match:
            continue
        page, code, text = match.groups()
        first = page != previous or ended or code == '@' or '<%>' in text
        entries = pages.setdefault(page, [])
        if entries:
            entries[-1][2] = first
        words = parse_words(text)
        last = words[-1] if words else ''
        flag = None
        if re.fullmatch('[a-z]+', last):
            flag = int(last.endswith('m') or ONE.fullmatch(last) is not None)
        entries.append([len(words), first, True, flag])
        previous, ended = page, '<$>' in text
    return languages, {p: [r for r in entries if r[0]] for p, entries in pages.items()
                       if any(r[0] for r in entries)}


def matched(page, mutate=False):
    cutoff = median(row[0] for row in page)
    groups = {}
    for length, first, final, bit in page:
        if first or bit is None:
            continue
        if final and (length < cutoff or (mutate and length == cutoff)):
            continue
        slots = groups.setdefault(length, ([], []))
        slots[0 if final else 1].append(bit)
    return [(len(a), a+b) for a, b in groups.values() if a and b]


def contributions(a, b, c, d):
    n = a+b+c+d
    return a*d/n, b*c/n


def percentile(values, q):
    pos = q*(len(values)-1)
    j = int(pos)
    return values[j] + (pos-j)*(values[min(j+1, len(values)-1)]-values[j])


def interval(terms, draws):
    numerators, denominators = zip(*terms)
    ratios = []
    if any(denominators):
        for sample in draws:
            denominator = sum(denominators[j] for j in sample)
            if denominator:
                ratios.append(sum(numerators[j] for j in sample)/denominator)
    if not ratios:
        return math.nan, math.nan, len(draws)
    ratios.sort()
    return percentile(ratios, .025), percentile(ratios, .975), len(draws)-len(ratios)


def toy(mutate):
    lines = """<f1r> <! $L=A>
<f1r.1,@P0> aa.bb
<f1r.2,+P0> aa.bb.cc
<f1r.3,+P0> aa.bb.cc.sh
<f1r.4,+P0> aa,bb.aim<$>
<f1r.5,@P0> aa.bb.?
<f2r> <! $L=B>
<f2r.1,@P0> aa.bb
<f2r.2,+P0> aa.bb.cc
<f2r.3,+P0> aa.bb.cc.dd
<f2r.4,+P0> aa.bb.cc.sh""".splitlines()
    tags, pages = parse_pages(lines)
    # Cross-products are (6/8, 2/8) and (2/6, 2/6), hence 13/7.
    terms = [contributions(*map(Fraction, x)) for x in [(3, 1, 2, 2), (1, 1, 2, 2)]]
    lo, hi, empty = interval([(1, 1), (3, 3), (0, 0)], [[0, 1], [1, 1], [2, 2]])
    tests = {
        'section': tags == {'f1r': 'A', 'f2r': 'B'},
        'median tie': matched(pages['f1r'], mutate) == [(1, [1, 0])],
        'even median and page isolation': matched(pages['f2r'], mutate) == [(1, [1, 0])],
        'unreadable single': pages['f1r'][-1] == [3, True, True, None],
        'one glyph': pages['f1r'][2][-1] == 1 and not ONE.fullmatch('shy'),
        'separators': parse_words('a,b<~>c<->d.[ee:ff]{g}<!xx>') == ['a', 'b', 'c', 'd', 'eeg'],
        'exact odds': sum(t[0] for t in terms)/sum(t[1] for t in terms) == Fraction(13, 7),
        'paired': (lo, hi, empty) == (1, 1, 1),
    }
    if not all(tests.values()):
        raise SystemExit('Toy failed: ' + repr([k for k, v in tests.items() if not v]))
    return [('check', 'status')] + [(k, 'pass') for k in tests]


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


REFERENCE = {('ZL3b', 'A'): (27, 2), ('ZL3b', 'B'): (39, 4),
             ('IT2a', 'A'): (34, 2), ('IT2a', 'B'): (48, 5)}


def simulate(page, rng, raise_odds):
    num = den = 0.0
    for exposed, pool in page:
        labels = pool.copy()
        rng.shuffle(labels)
        a = sum(labels[:exposed])
        c = sum(labels[exposed:])
        n = len(pool)
        successes = a+c
        if raise_odds and 0 < successes < n:
            # p/(2+p) converts the baseline probability p to odds multiplied by 1.5.
            chance = successes/(2*n+successes)
            a += sum(rng.random() < chance for _ in range(exposed-a))
        top, bottom = contributions(a, exposed-a, c, n-exposed-c)
        num += top
        den += bottom
    return num, den


def trial_set(pages):
    sampler = Random(747)
    n = len(pages)
    draws = [sampler.choices(range(n), k=n) for _ in range(2000)]
    rng = Random(747)
    for raised in (True, False):
        for trial in range(20):
            synthetic = [simulate(page, rng, raised) for page in pages]
            lo, hi, dropped = interval(synthetic, draws)
            yield ('raised' if raised else 'plain', trial, lo, hi, dropped)


def run(verify):
    directory = Path(os.environ['REPO'])/'voynich_20261028'/'data'
    copies = [('reading', 'section', 'arm', 'trial', 'low', 'high', 'dropped', 'called')]
    checks = [('reading', 'section', 'check', 'expected', 'actual', 'status')]
    summary = [('reading', 'section', 'pages', 'informative', 'raised', 'plain', 'plain_upper_below_1.5',
                'testable')]
    for reading in ('ZL3b', 'IT2a'):
        with (directory/(reading+'-n.txt')).open(encoding='utf-8') as f:
            headers, data = parse_pages(f)
        if reading == 'ZL3b':
            zl_language = headers
        for section in ('A', 'B'):
            sample = [matched(data[p]) for p in sorted(data) if zl_language.get(p) == section]
            strata = sum(len(page) for page in sample)
            calls = {'raised': 0, 'plain': 0}
            narrow = 0
            for arm, trial, lo, hi, dropped in trial_set(sample):
                calls[arm] += lo > 1
                narrow += arm == 'plain' and hi < 1.5
                copies.append((reading, section, arm, trial, f'{lo:.10f}', f'{hi:.10f}', dropped,
                               int(lo > 1)))
            testable = int(calls['raised'] >= 16)
            row = (reading, section, len(sample), strata, calls['raised'], calls['plain'], narrow, testable)
            summary.append(row)
            print(row, flush=True)
            target_strata, target_hits = REFERENCE[reading, section]
            for field, target, actual in [('strata', target_strata, strata),
                                           ('raised', target_hits, calls['raised']),
                                           ('plain', 0, calls['plain']),
                                           ('testable', 0, testable)]:
                checks.append((reading, section, field, target, actual, 'pass' if actual == target else 'fail'))
    emit('controls', summary, verify)
    emit('copies', copies, verify)
    emit('checks', checks, verify)
    if len(checks) != 17 or any(row[-1] != 'pass' for row in checks[1:]):
        raise SystemExit('Recount mismatch. See checks.csv')
    print('Supported')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--toy', action='store_true')
    parser.add_argument('--mutate', action='store_true')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    emit('toy', toy(args.mutate), True)
    if not args.toy:
        run(args.verify)
