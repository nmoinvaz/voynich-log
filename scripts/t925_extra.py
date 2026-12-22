"""T925 extras (exploratory): singleton leaves, share of 2,000-draw runs whose leaf lower end is at or below zero."""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t925_pass2 as P
import numpy as np
conv = dict(P.CONV); res, sd = P.cell(conv)
blocks, vocab = P.read(conv)
S = [r for r in P.records(blocks, vocab, conv) if r['readable'] and not r['start']]
D = P.dvals(S, sd)
pages_per_leaf = collections.defaultdict(set)
for r in S: pages_per_leaf[P.leaf(r['page'])].add(r['page'])
print('singleton leaves (one page ID):', sum(len(v) == 1 for v in pages_per_leaf.values()), 'of', len(pages_per_leaf))
print('pages per leaf:', collections.Counter(len(v) for v in pages_per_leaf.values()))
kl, sl, cl = P.sums(S, D, lambda r: P.leaf(r['page']))
kp, sp, cp = P.sums(S, D, lambda r: r['page'])
for name, sm, ct in (('leaf', sl, cl), ('page', sp, cp)):
    lo = np.array([P.boot(sm, ct, 2000, np.random.default_rng(20000 + s))[0][0] for s in range(1000)])
    print(name, '1000 seeds x 2000 draws: lower end <= 0 in', int((lo <= 0).sum()), 'runs; mean', round(float(lo.mean()), 6), 'sd', round(float(lo.std(ddof=1)), 6), 'min', round(float(lo.min()), 6), 'max', round(float(lo.max()), 6))
