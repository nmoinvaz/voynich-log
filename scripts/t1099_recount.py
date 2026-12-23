"""Independent cross-quire vocabulary comparison on the ZL reading."""
import argparse
from collections import Counter, defaultdict, namedtuple
import csv
import hashlib
import io
from itertools import combinations, product
from math import fsum, isclose, log, sqrt
import os
from pathlib import Path
import re
from statistics import fmean

from numpy.random import default_rng

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/t1099'
Page = namedtuple('Page', 'quire hand section language band')


def vectors(documents):
    counts = [Counter(w for w in doc if len(w) >= 2) for doc in documents]
    n = len(counts)
    df = Counter(w for bag in counts for w in bag)
    idf = {w: 1+log((1+n)/(1+k)) for w, k in df.items() if 2 <= k <= .95*n}
    for bag in counts:
        weights = {w: freq*idf[w] for w, freq in bag.items() if w in idf}
        norm = sqrt(fsum(x*x for x in weights.values()))
        yield {w: value/norm for w, value in weights.items()}


def dot(a, b):
    return fsum(x*b.get(w, 0.) for w, x in a.items())


def links(pages, docs, mutate=False):
    bags = list(vectors(docs))
    result = {k: [] for k in 'SHX'}
    for i, j in combinations(range(len(pages)), 2):
        a, b = pages[i], pages[j]
        if a.quire == b.quire and not mutate:
            continue
        same = a.hand == b.hand, a.section == b.section
        key = {(True, True): 'S', (True, False): 'H', (False, True): 'X'}.get(same)
        if key:
            result[key].append((i, j, dot(bags[i], bags[j])))
    return result


def partition(pages, other):
    blocks = defaultdict(list)
    labels = []
    for i, p in enumerate(pages):
        fixed, free = (p.hand, p.section) if other == 'H' else (p.section, p.hand)
        blocks[fixed, p.language, p.band].append(i)
        labels.append(free)
    return labels, list(blocks.values())


def draws(labels, blocks, seed, n):
    rng = default_rng(seed)
    for start in range(0, n, 500):
        size = min(500, n-start)
        batch = [labels.copy() for _ in range(size)]
        for group in blocks:
            if len(group) < 2:
                continue
            items = [labels[i] for i in group]
            # Keep constant groups in the stream as well.
            shuffled = rng.permuted([items]*size, axis=1).tolist()
            for row, perm in zip(batch, shuffled, strict=True):
                for i, value in zip(group, perm, strict=True):
                    row[i] = value
        yield from batch


def difference(edges, labels):
    inside, outside = [], []
    for i, j, value in edges:
        (inside if labels[i] == labels[j] else outside).append(value)
    if not inside or not outside:
        return None
    return fmean(inside)-fmean(outside)


def original_call(p, q):
    if max(p, q) < .01:
        return 'topic'
    if min(p, q) > .05:
        return 'no topic effect'
    return 'mixed'


def toy(mutate):
    docs = ['aa aa bb both x only'.split(), 'bb both x'.split(),
            'aa both'.split(), ['both']]
    v = list(vectors(docs))
    pages = [Page(q, h, s, '-', 0) for q, h, s in
             [('a','1','p'), ('b','1','p'), ('a','1','t'), ('c','2','p')]]
    groups = links(pages, docs, mutate)
    actual = {name: [(i,j) for i,j,_ in rows] for name, rows in groups.items()}
    tests = {
        'cross quire': actual == {'S': [(0,1)], 'H': [(1,2)], 'X': [(0,3),(1,3)]},
        'manual cosine': set(v[0]) == {'aa', 'bb'} and isclose(dot(v[0], v[1]), 1/sqrt(5)),
        'call': original_call(.001,.001) == 'topic' and original_call(.1,.1) == 'no topic effect'
                and original_call(.01,.05) == 'mixed',
    }
    pages = [Page(i, '1', 'p' if i%6 < 3 else 't', str(i//6), 0) for i in range(12)]
    rows = links(pages, [['common', 'marker'+p.section] for p in pages])
    labels, blocks = partition(pages, 'H')
    edges = rows['S']+rows['H']
    choices = [''.join('p' if j in subset else 't' for j in range(6))
               for subset in combinations(range(6), 3)]
    exact = {a+b: difference(edges, a+b) for a,b in product(choices, repeat=2)}
    planted = difference(edges, labels)
    tests['planted signal'] = planted == 1 and sum(x >= planted for x in exact.values()) == 2
    tests['all assignments'] = len(exact) == 400 and len(blocks) == 2
    sample = list(draws(labels, blocks, 656, 1000))
    tests['blocked draws'] = (len({''.join(s) for s in sample}) > 300
                              and all(''.join(s) in exact for s in sample))
    failed = [k for k, ok in tests.items() if not ok]
    if failed:
        raise SystemExit('Toy failed: '+str(failed))
    return [('check','status')]+[(k,'pass') for k in tests]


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
