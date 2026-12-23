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


def read_pages(source, mapping):
    hands = {row['folio']: row['hand'] for row in csv.DictReader(io.StringIO(mapping))}
    headers, data = {}, defaultdict(list)
    for line in source.splitlines():
        head = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', line)
        if head:
            headers[head[1]] = dict(re.findall(r'\$(\w)=(\w+)', head[2]))
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.\d+,[@+*=~&/!]?[A-Z]\w?>\s*(.*)', line)
        if m:
            text = re.sub(r'\[([^]]*)\]', lambda hit: hit[1].partition(':')[0], m[2])
            plain = re.sub('<[^>]*>', '', text.replace('<->', '.'))
            plain = re.sub(r'\{([^}]*)\}', r'\1', plain)
            data[m[1]].extend(t for t in re.split('[.,]', plain) if re.fullmatch('[a-z]+', t))
    aliases = {'f101r': 'f101r1', 'f101v': 'f101v2'}
    ids = {p: hands[aliases.get(p,p)] for p in headers
           if len(data[p]) >= 50 and aliases.get(p,p) in hands}
    ranks = sorted(ids, key=lambda p: len(data[p]))
    bands = {p: 3*i//len(ranks) for i,p in enumerate(ranks)}
    pages = [Page(headers[p]['Q'], ids[p], headers[p]['I'], headers[p].get('L','-'), bands[p])
             for p in ids]
    return pages, [data[p] for p in ids]


def compare(groups, pages, other, seed):
    edges = groups['S']+groups[other]
    labels, blocks = partition(pages, other)
    actual = difference(edges, labels)
    simulated = sorted(x for assignment in draws(labels, blocks, seed, 10000)
                       if (x := difference(edges, assignment)) is not None)
    if not simulated:
        raise ValueError('No valid label permutations')
    point = .99*(len(simulated)-1)
    a = int(point)
    q = simulated[a]+(point-a)*(simulated[min(a+1,len(simulated)-1)]-simulated[a])
    upper = sum(x >= actual-1e-12 for x in simulated)
    return actual, fmean(simulated), q, (1+upper)/10001, upper, 10000-len(simulated)


def run(verify):
    folder = Path(os.environ.get('DATA', ROOT/'dl'))
    sources = [('path_under_DATA','sha256')]
    inputs = []
    for path in ('ivtff/ZL3b-n.txt','t457_topic/repo/nmf-notebooks/nmf_out/nmf_6_map.csv'):
        raw = (folder/path).read_bytes()
        sources.append((path, hashlib.sha256(raw).hexdigest()))
        inputs.append(raw.decode('utf-8'))
    pages, docs = read_pages(*inputs)
    groups = links(pages, docs)
    summaries = [('class','pairs','mean')]
    nulls = [('gap','actual','null_mean','p99','p','upper_count','undefined')]
    checks = [('unit','metric','target','recount','tolerance','status')]

    def check(key, field, want, got, tol=0):
        ok = abs(got-want) <= tol if tol else got == want
        checks.append((key, field, want, got, tol, 'pass' if ok else 'fail'))

    for key, n, expected in [('S',3839,.1296), ('H',2611,.1320), ('X',2936,.0655)]:
        items = groups[key]
        if len(items) < 200:
            raise SystemExit('Insufficient pairs in '+key)
        score = fmean(x for _,_,x in items)
        summaries.append((key, len(items), score))
        check(key, 'pairs', n, len(items))
        check(key, 'mean', expected, score, .00005)
    ps = []
    for other, seed, ref in [('H', 656, (-.0023, -.0149, -.0048, .0021)),
                             ('X', 657, (.0642, .0636, .0649, .148))]:
        label = 'S-'+other
        values = compare(groups, pages, other, seed)
        nulls.append((label, *values))
        ps.append(values[3])
        for metric, want, got in zip(nulls[0][1:5], ref, values[:4], strict=True):
            tol = .0005 if metric == 'p' and other == 'X' else .00005
            check(label, metric, want, got, tol)
    check('ZL', 'call', 'mixed', original_call(*ps))
    for name, table in [('inputs',sources), ('means',summaries), ('nulls',nulls), ('checks',checks)]:
        emit(name, table, verify)
    print(len(pages), summaries[1:], nulls[1:], original_call(*ps), flush=True)
    if len(checks) != 16 or any(row[-1] != 'pass' for row in checks[1:]):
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
