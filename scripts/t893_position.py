"""T893 exploratory: single-reader status by rank of the union start (descriptive; not T886's rule).
usage: python3 -I -B t893_position.py RECOUNT_PAGES_CSV OUTDIR"""
import sys, csv, os
from fractions import Fraction
rows = list(csv.DictReader(open(sys.argv[1])))
def tail(ps, x):
    d = [Fraction(1)]
    for q in ps:
        new = [Fraction(0)] * (len(d) + 1)
        for i, v in enumerate(d):
            new[i] += v * (1 - q); new[i + 1] += v * q
        d = new
    return sum(d[x:])
out = []
for name, pick in (('last', lambda U: -1), ('first', lambda U: 0)):
    X = 0; ps = []
    for r in rows:
        U = r['union'].split(); only = set(r['single_starts'].split())
        n, k = int(r['n']), int(r['k'])
        X += U[pick(U)] in only
        if 0 < k < n: ps.append(Fraction(k, n))
    mu = float(sum(Fraction(int(r['k']), int(r['n'])) for r in rows))
    out.append((name, X, mu, float(tail(ps, X))))
    print(name, 'X', X, 'mean %.2f' % mu, 'upper p %.6g' % float(tail(ps, X)))
# last union start only on pages with n>=3 (so the last differs from the first)
X = 0; ps = []
for r in rows:
    n, k = int(r['n']), int(r['k'])
    if n < 3: continue
    U = r['union'].split(); X += U[-1] in set(r['single_starts'].split())
    if 0 < k < n: ps.append(Fraction(k, n))
print('last, n>=3 pages only', len([r for r in rows if int(r['n']) >= 3]), 'X', X, 'upper p %.6g' % float(tail(ps, X)),
      'mean %.2f' % float(sum(ps)))
n2 = [r for r in rows if int(r['n']) == 2]
print('n=2 pages', len(n2), 'with k=1', sum(int(r['k']) == 1 for r in n2), 'last single', sum(r['union'].split()[-1] in set(r['single_starts'].split()) for r in n2))
with open(os.path.join(sys.argv[2], 'position_exploratory.csv'), 'w') as f:
    w = csv.writer(f); w.writerow(['edge', 'X', 'null_mean', 'upper_p']); w.writerows(out)
