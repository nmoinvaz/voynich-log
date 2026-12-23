"""Recount the nearest-distance plant using only exchanged pair scores."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
import hashlib
import io
from itertools import combinations, permutations
from math import sqrt
import os
from pathlib import Path
from random import Random
import re
from statistics import fmean, pstdev

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/t1084'
TOK = re.compile(r'c[tkpf]h|[cs]h|[a-z]')
LIMITS = (3, 6, 10, 15)
LINK = {'q': {'ch', 'sh'}, 'y': {'o', 'd'}, 'o': {'q'}, 's': {'q'}, 'd': {'q'}}


def pairs(lines, mutate=False):
    eligible = set()
    last = None
    for line in lines:
        header = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=[AB]', line)
        if header:
            eligible.add(header[1])
            continue
        entry = re.match(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)', line)
        if not entry or entry[1] not in eligible:
            continue
        page, prefix, text = entry.groups()
        text = re.sub(r'\[([^]]*)\]', lambda m: m[1].partition(':')[0], text)
        start = prefix == '@' or '<%>' in text
        clean = re.sub(r'<[^>]*>', '', text.replace('<->', '.'))
        clean = re.sub(r'\{([^}]*)\}', r'\1', clean)
        words = [w for w in re.split('[.,]', clean) if re.fullmatch('[a-z]+', w)]
        if not words:
            continue
        width = sum(len(w) if mutate else len(TOK.findall(w)) for w in words)
        first = TOK.match(words[-1])[0]
        if len(first) == 3:
            first = first[1]
        if first not in ('q', 'ch', 'sh', 'o', 'd', 'y', 's', 't', 'k', 'p', 'f'):
            first = 'other'
        if last and not start and last[0] == page:
            distance = abs(width-last[1])
            yield (bisect_right(LIMITS, distance), page), last[2], first
        last = None if '<$>' in text else (page, width, first)


def linked(x, y):
    return y in LINK.get(x, ())


def expectation(upper, lower):
    freq = Counter(lower)
    return sum(freq[y] for x in upper for y in LINK.get(x, ()))/len(upper)


def points(upper, lower):
    return sum(map(linked, upper, lower))


def trend(counts, means):
    values = [n/e for n, e in zip(counts, means, strict=True) if e]
    if len(values) < 3:
        raise ValueError('Too few bins')
    # The number below minus the number above is twice the centered midrank.
    ranks = [sum((v > u)-(v < u) for u in values) for v in values]
    x = [2*i+1-len(values) for i in range(len(values))]
    denom = sqrt(sum(t*t for t in x)*sum(r*r for r in ranks))
    return sum(a*b for a, b in zip(x, ranks))/denom if denom else 0.


def improving(upper, lower):
    gains = []
    for i, j in combinations(range(len(lower)), 2):
        a, b = upper[i], upper[j]
        c, d = lower[i], lower[j]
        change = linked(a, d)+linked(b, c)-linked(a, c)-linked(b, d)
        if change > 0:
            gains.append((change, i, j))
    return sorted(gains)


def plant(groups, goal, rng):
    # Only nearest-bin groups enter this function.
    work = [(a, list(b)) for a, b in groups]
    value = sum(points(a, b) for a, b in work)
    options = [improving(a, b) for a, b in work]
    while value < goal:
        pool = [(k, delta, i, j) for k, moves in enumerate(options)
                for delta, i, j in moves if delta <= goal-value]
        if not pool:
            break
        k, delta, i, j = rng.choice(pool)
        a, b = work[k]
        b[i], b[j] = b[j], b[i]
        options[k] = improving(a, b)
        value += delta
    for (a, b), (u, v) in zip(groups, work, strict=True):
        if a != u or Counter(b) != Counter(v):
            raise ValueError('Page margins changed')
    if value != sum(points(a, b) for a, b in work):
        raise ValueError('Wrong exchange gain')
    return value, value >= goal


def toy(mutate):
    raw = """<f1r> <! $L=A>
<f1r.1,@P0> y
<f1r.2,+P0> o
<f1r.3,+P0> <%>d
<f1r.4,+P0> q<$>
<f1r.5,+P0> ch
<f2v> <! $L=B>
<f2v.1,+P0> y
<f2v.2,@P0> q
<f2v.3,+P0> ?.o<->sh,?""".splitlines()
    tests = {'adjacency': list(pairs(raw)) == [
        ((0, 'f1r'), 'y', 'o'), ((0, 'f1r'), 'd', 'q'), ((0, 'f2v'), 'q', 'sh')]}
    edges = []
    for n in (2, 3, 5, 6, 9, 10, 14, 15):
        stream = [raw[0], raw[1], '<f1r.2,+P0> '+'ckh'*n+'sh']
        edges.append(next(pairs(stream, mutate))[0][0])
    tests['compound cutoffs'] = edges == [0, 1, 1, 2, 2, 3, 3, 4]
    a, b = ('q', 'y', 's'), ('o', 'ch', 'q')
    avg = fmean(points(a, v) for v in permutations(b))
    tests['exact exchange'] = avg == expectation(a, b) == 1
    tests['tied ranks'] = abs(trend([1, 2, 2], [1]*3)-sqrt(.75)) < 1e-12
    tests['flat ranks'] = trend([1]*3, [1]*3) == 0
    group = [(a[:2], b[:2])]
    tests['plant'] = plant(group, 2, Random(761)) == (2, True)
    tests['no overshoot'] = plant(group, 1, Random(761)) == (0, False)
    failed = [k for k, ok in tests.items() if not ok]
    if failed:
        raise SystemExit('Toy failed: '+str(failed))
    return [('test', 'status')]+[(k, 'pass') for k in tests]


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
    'ZL3b': (3311, 196, 1321, 917, 461, 204, 408, 90.5, 56., 22.4, 8.7, 34.2, -.80, 20, 6, 2, 0),
    'IT2a': (3277, 196, 1378, 922, 420, 161, 396, 93.1, 54.7, 18.5, 7.2, 30.9, -.80, 20, 2, 0, 0),
}
FIELDS = ['pairs', 'pages'] + [f'n{i}' for i in range(5)] + [f'E{i}' for i in range(5)] + [
    'cut', 'complete', 'detected', 'false', 'testable']


def margins(lines):
    groups = defaultdict(list)
    for key, a, b in pairs(lines):
        groups[key].append((a, b))
    sizes, means = [0]*5, [0.]*5
    layout = []
    for (i, page), endpoints in sorted(groups.items()):
        upper, lower = zip(*endpoints)
        sizes[i] += len(upper)
        means[i] += expectation(upper, lower)
        layout.append((i, upper, lower))
    return sizes, means, layout, len({page for _, page in groups})


def exchange(layout, rng, retain=False):
    totals = [0]*5
    nearest = []
    for i, upper, lower in layout:
        assigned = list(lower)
        rng.shuffle(assigned)
        totals[i] += points(upper, assigned)
        if retain and not i:
            nearest.append((upper, assigned))
    return totals, nearest


def simulate(name, lines, audit, trials):
    sizes, means, layout, pages = margins(lines)
    rng = Random(761)
    draws = [exchange(layout, rng)[0] for _ in range(10000)]
    for i, column in enumerate(zip(*draws)):
        avg = fmean(column)
        se = pstdev(column)/sqrt(len(column))
        audit.append((name, i, sizes[i], means[i], avg, se, avg-means[i]))
        if abs(avg-means[i]) > 4*se+1e-9:
            raise ValueError(f'Exchange mean outside tolerance for {name} bin {i}')
    null = sorted(trend(counts, means) for counts in draws)

    def tail(r):
        return (1+bisect_right(null, r+1e-12))/(1+len(null))

    cut = max(r for r in null if tail(r) < .05)
    copies = [exchange(layout, rng, True) for _ in range(20)]
    detected = complete = noisy = 0
    rate = min(1., 1.37*means[0]/sizes[0])
    for j, (base, nearest) in enumerate(copies, 1):
        plain = trend(base, means)
        noisy += tail(plain) < .05
        goal = sum(rng.random() < rate for _ in range(sizes[0]))
        reached, done = plant(nearest, goal, rng)
        raised = trend([reached]+base[1:], means)
        hit = done and tail(raised) < .05
        complete += done
        detected += hit
        trials.append((name, j, *base, plain, tail(plain), goal, reached, int(done),
                       raised, tail(raised), int(hit)))
    return (sum(sizes), pages, *sizes, *means, cut, complete, detected, noisy, int(detected >= 16))


def run(verify):
    directory = Path(os.environ.get('DATA', ROOT/'dl'))
    sources = [('path_under_DATA', 'sha256')]
    audit = [('reading', 'bin', 'pairs', 'exact', 'mean', 'mc_se', 'difference')]
    trials = [('reading', 'trial', 'plain0', 'plain1', 'plain2', 'plain3', 'plain4',
               'plain_rho', 'plain_p', 'goal', 'reached', 'complete', 'rho', 'p', 'detected')]
    summaries = [('reading', *FIELDS)]
    checks = [('reading', 'metric', 'published', 'recount', 'tolerance', 'status')]
    for name, target in REFERENCE.items():
        relative = Path('ivtff')/(name+'-n.txt')
        raw = (directory/relative).read_bytes()
        sources.append((str(relative), hashlib.sha256(raw).hexdigest()))
        row = simulate(name, raw.decode('utf8').splitlines(), audit, trials)
        summaries.append((name, *row))
        print(name, row, flush=True)
        for label, want, got in zip(FIELDS, target, row, strict=True):
            tol = .05 if label.startswith('E') else .005 if label == 'cut' else 0
            status = 'pass' if abs(got-want) <= tol else 'fail'
            checks.append((name, label, want, got, tol, status))
    for path, rows in [('inputs', sources), ('exchange', audit), ('trials', trials),
                       ('controls', summaries), ('checks', checks)]:
        emit(path, rows, verify)
    if len(checks) != 35 or any(r[-1] != 'pass' for r in checks[1:]):
        raise SystemExit('Refuted. See checks.csv')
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
