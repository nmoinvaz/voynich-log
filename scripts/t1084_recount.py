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



if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--toy', action='store_true')
    parser.add_argument('--mutate', action='store_true')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    emit('toy', toy(args.mutate), args.verify)
