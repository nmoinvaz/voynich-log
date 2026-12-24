"""Exploratory, after the judged counts: the per-page form of the T296 rule on the manuscript."""
import random
from t1739_recount import load, manuscript, tables, pooled

def per_page(rows, weighted):
    out = []
    for r in rows:
        n = sum(r[b + 1] for b in (0, 4, 8) if r[b + 1] and r[b + 3])
        if n:
            out.append((pooled(r), n if weighted else 1))
    return out

def mean(v):
    return sum(x * w for x, w in v) / sum(w for _, w in v)

lines = load('kept')
print('text,weighting,pages,delta,lo,hi')
for L in 'BA':
    rows = tables(manuscript(lines, L))[0]
    for name, weighted in (('equal', False), ('same_pairs', True)):
        v = per_page(rows, weighted)
        rng = random.Random(3)
        b = sorted(mean(rng.choices(v, k=len(v))) for _ in range(2000))
        print(f'{L},{name},{len(v)},{mean(v):.6f},{b[50]:.6f},{b[1949]:.6f}')
