"""Rebuild the paragraph-room power gate on synthetic final words only."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
import hashlib
import io
import math
import os
from pathlib import Path
from random import Random
import re
from statistics import fmean, median, pstdev

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results'/'t1077'
GLYPH = re.compile(r'c[tkpf]h|[cs]h|[a-z]|@\d+;|.')
HEADER = re.compile(r'<(f\d+[rv]\d?)>\s*<!(.*)>')
ENTRY = re.compile(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&/!]?)P\w?>\s*(.*)')


def parse_line(text):
    text = re.sub(r'\[([^]]*)\]', lambda m: m[1].partition(':')[0], text)
    text = re.sub(r'<[!@][^>]*>', '', text)
    text = re.sub(r'\{([^}]*)\}', r'\1', text)
    text = re.sub(r'<[-~]>', '.', text)
    text = re.sub(r'<[^>]*>|\s', '', text)
    pieces = [s for s in re.split('[.,]', text) if s]
    width = sum(len(GLYPH.findall(s.replace("'", ''))) for s in pieces)+len(pieces)-1
    return width, [s if re.fullmatch('[a-z]+', s) else None for s in pieces]


def paragraphs(lines):
    result = {'A': [], 'B': []}
    tags = {}
    previous = None
    for line in lines:
        header = HEADER.match(line)
        if header:
            tag = re.search(r'\$L=([AB])', header[2])
            if tag:
                tags[header[1]] = tag[1]
            continue
        m = ENTRY.match(line)
        if not m or m[1] not in tags:
            continue
        page, marker, text = m.groups()
        group = result[tags[page]]
        if page != previous or marker == '@' or '<%>' in text:
            group.append((page, []))
        group[-1][1].append(parse_line(text))
        previous = None if '<$>' in text else page
    return result


def quantile(ordered, q):
    pos = q*(len(ordered)-1)
    k = int(pos)
    return ordered[k]+(pos-k)*(ordered[min(k+1, len(ordered)-1)]-ordered[k])


def bins(room):
    ranked = sorted(room)
    lo, hi = quantile(ranked, 1/3), quantile(ranked, 2/3)
    return [(int(r >= hi), int(r <= lo)) for r in room]


def difference(values, membership, mutate=False):
    high = fmean(v for v, (top, _) in zip(values, membership) if top)
    low = fmean(v for v, (_, bottom) in zip(values, membership) if bottom)
    return low-high if mutate else high-low


def pick(edges, u):
    return 1 + bisect_right(edges, u*edges[-1])


def weights(counts, slope):
    edges = []
    center = (len(counts)+1)/2
    total = 0.
    for size, n in enumerate(counts, start=1):
        total += n*math.exp((size-center)*slope)
        edges.append(total)
    return edges


def toy(mutate):
    lines = """<f1r> <! $L=A>
<f1r.1,@P0> aa.bb
<f1r.2,+P0> cc.dd
<f1r.3,+P0> ee.ff<$>
<f1r.4,+P0> aa
<f1r.5,+P0> <%>yy
<f1v> <! $L=B>
<f1v.1,+P0> aa""".splitlines()
    data = paragraphs(lines)
    rooms = [0, 1, 1, 2, 3, 3, 4]
    sides = bins(rooms)
    picks = [pick(weights([1, 0, 1], top-bottom), .5) for top, bottom in sides]
    tests = {
        'blocks': [[len(b) for _, b in data[k]] for k in ('A', 'B')] == [[3, 1, 1], [1]],
        'two prior lines': [p for p, b in data['A'] if len(b) >= 3] == ['f1r'],
        'physical units': parse_line("c'h<->@123;,?")[0] == 5,
        'terciles': sides == [(0, 1)]*3 + [(0, 0)] + [(1, 0)]*3,
        'overlap': bins([1, 1, 1]) == [(1, 1)]*3,
        'positive plant': difference(picks, sides, mutate) == 2,
    }
    failed = [k for k, ok in tests.items() if not ok]
    if failed:
        raise SystemExit('Toy failed: '+str(failed))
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


REFERENCE = {
    'ZL3b-A': (137, 2, 135, .232, 1, .46484),
    'ZL3b-B': (420, 59, 361, .133, 5, .26525),
    'IT2a-A': (158, 6, 152, .235, 3, .46909),
    'IT2a-B': (435, 73, 362, .078, 2, .15595),
}


def prepare(blocks):
    interior = Counter(w for _, block in blocks for _, row in block for w in row[1:-1] if w)
    pool = defaultdict(Counter)
    continuing, ends, used = [], [], []
    for page, block in blocks:
        flags = [False]
        for (_, upper), (_, lower) in zip(block, block[1:]):
            join = False
            if upper and lower and upper[-1] and lower[0]:
                opener = lower[0]
                join = interior[opener] == 0 or interior[upper[-1]+opener] > interior[opener]
            flags.append(join)
        for j, (physical, words) in enumerate(block):
            lengths = [len(GLYPH.findall(w)) if w else 0 for w in words]
            pool[page].update(filter(None, lengths))
            trimmed = lengths[int(flags[j]):]
            sizes = list(filter(None, trimmed))
            if not trimmed or not trimmed[-1] or len(sizes) < 4:
                continue
            if j < len(block)-1:
                lower = block[j+1][1]
                if lower and lower[0] and not flags[j+1]:
                    continuing.extend(sizes)
            else:
                rest = fmean(sizes[:-1])
                ends.append(sizes[-1]-rest)
                if j >= 2:
                    width = median(row[0] for row in block[:-1])
                    used.append((page, physical-sizes[-1], width, rest))
    sd = pstdev(continuing)
    max_size = max(max(counts, default=0) for counts in pool.values())
    pages = {page: [freq[k] for k in range(1, max_size+1)] for page, freq in pool.items()}
    return used, pages, sd, len(ends), fmean(ends)/sd


def uniforms(seed, trials, n):
    rng = Random(seed)
    return [[rng.random() for _ in range(n)] for _ in range(trials)]


def synthetic(rows, pools, sd, theta, sample):
    sides = bins([1-(without-1)/width for _, without, width, _ in rows])
    tables = {}
    inputs = []
    for (page, without, width, rest), (top, bottom) in zip(rows, sides):
        sign = top-bottom
        if (page, sign) not in tables:
            tables[page, sign] = weights(pools[page], theta*sign/sd)
        inputs.append((tables[page, sign], without, width, rest))
    for draws in sample:
        shifts, room = [], []
        for u, (cdf, without, width, rest) in zip(draws, inputs):
            replacement = pick(cdf, u)
            shifts.append((replacement-rest)/sd)
            room.append(1-(without+replacement)/width)
        groups = bins(room)
        yield difference(shifts, groups), shifts, groups


def calibrate(rows, pools, sd, target):
    calibration = uniforms(1716, 200, len(rows))

    def mean_at(theta):
        return fmean(x for x, _, _ in synthetic(rows, pools, sd, theta, calibration))

    low, high = 0., 1.
    while mean_at(high) < target:
        low, high = high, 2*high
        if high > 64:
            raise SystemExit('Control target unreachable')
    for _ in range(30):
        theta = (low+high)/2
        if mean_at(theta) < target:
            low = theta
        else:
            high = theta
    return high, mean_at(high), mean_at(0.)


def resamples(rows):
    ids = {}
    ix = [ids.setdefault(row[0], len(ids)) for row in rows]
    rng = Random(716)
    n = len(ids)
    return ix, [rng.choices(range(n), k=n) for _ in range(2000)]


def interval(ix, samples, shifts, groups):
    n = max(ix)+1
    terms = [[0., 0, 0., 0] for _ in range(n)]
    for j, d, (upper, lower) in zip(ix, shifts, groups):
        row = terms[j]
        if upper:
            row[0] += d
            row[1] += 1
        if lower:
            row[2] += d
            row[3] += 1
    values = []
    for selection in samples:
        h = l = 0.
        a = b = 0
        for i in selection:
            s, na, t, nb = terms[i]
            h += s
            a += na
            l += t
            b += nb
        if a and b:
            values.append(h/a-l/b)
    values.sort()
    return quantile(values, .025), quantile(values, .975), len(samples)-len(values)


def run(verify):
    directory = Path(os.environ.get('DATA', ROOT/'dl'))
    sources = [('path_under_DATA', 'sha256')]
    controls = [('cell', 'final', 'left_out', 'used', 'pages', 'sd', 'baseline', 'target', 'theta',
                 'calibrated', 'untilted', 'mean_half_width', 'hits', 'plain_hits', 'testable')]
    checks = [('cell', 'metric', 'target', 'observed', 'tolerance', 'status')]
    trials = [('cell', 'arm', 'trial', 'synthetic_T', 'lower', 'upper', 'omitted', 'hit')]
    for name in ('ZL3b', 'IT2a'):
        path = Path('ivtff')/(name+'-n.txt')
        raw = (directory/path).read_bytes()
        sources.append((str(path), hashlib.sha256(raw).hexdigest()))
        sections = paragraphs(raw.decode('utf-8').splitlines())
        for section in 'AB':
            key = name+'-'+section
            expected = REFERENCE[key]
            rows, pools, sd, final, baseline = prepare(sections[section])
            if abs(baseline-expected[-1]) >= .000005:
                raise SystemExit(f'Pooled line contrast mismatch in {key}: {baseline}')
            target = expected[-1]/2
            theta, calibrated, zero = calibrate(rows, pools, sd, target)
            indices, draws = resamples(rows)
            held = uniforms(2716, 20, len(rows))
            widths, hits = [], Counter()
            for label, slope in [('raised', theta), ('plain', 0.)]:
                series = synthetic(rows, pools, sd, slope, held)
                for i, (score, shifts, groups) in enumerate(series):
                    lo, hi, empty = interval(indices, draws, shifts, groups)
                    hits[label] += lo > 0
                    if label == 'raised':
                        widths.append((hi-lo)/2)
                    trials.append((key, label, i, score, lo, hi, empty, int(lo > 0)))
            passed = int(hits['raised'] >= 16)
            row = (key, final, final-len(rows), len(rows), len(set(indices)), sd, baseline,
                   target, theta, calibrated, zero, fmean(widths), hits['raised'], hits['plain'], passed)
            print(row, flush=True)
            controls.append(row)
            for label, want, got, tol in zip(
                    ('final', 'left_out', 'used', 'target', 'hits', 'testable'),
                    (*expected[:5], 0), (*row[1:4], target, hits['raised'], passed),
                    (0, 0, 0, .0005, 0, 0)):
                checks.append((key, label, want, got, tol, 'pass' if abs(want-got) <= tol else 'fail'))
    emit('inputs', sources, verify)
    emit('controls', controls, verify)
    emit('trials', trials, verify)
    emit('checks', checks, verify)
    if len(checks) != 25 or any(r[-1] != 'pass' for r in checks[1:]):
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
