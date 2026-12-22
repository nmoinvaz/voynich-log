"""T893: recompute T886's control numbers from its stated rule (exact), and the seeded call counts.
usage: python3 -I -B t893_controls.py RECOUNT_PAGES_CSV OUTDIR"""
import sys, csv, os
from fractions import Fraction
from random import Random
from bisect import bisect_right
from itertools import accumulate
rows = [(r['page'], int(r['n']), int(r['k'])) for r in csv.DictReader(open(sys.argv[1]))]
out = sys.argv[2]
def dist(odds):
    d = [Fraction(1)]
    for _, n, k in rows:
        q = Fraction(k, n)
        new = [Fraction(0)] * (len(d) + 1)
        for i, v in enumerate(d):
            new[i] += v * (1 - q); new[i + 1] += v * q
        d = new
    return d
w = dist(1)
tot = sum(w)
# smallest cutoff c with P0(X>=c) <= .05
cut = next(c for c in range(len(w) + 1) if sum(w[c:]) <= Fraction(1, 20))
null_p = sum(w[cut:])
tilt = [v * 4 ** i for i, v in enumerate(w)]
plant_p = sum(tilt[cut:]) / sum(tilt)
print('cutoff', cut, 'null P(X>=cut) %.6f' % float(null_p), 'plant power %.6f' % float(plant_p),
      'P0(X>=cut-1) %.6f' % float(sum(w[cut - 1:])))
# seeded calls, integer weights, null then plant, Random(886), one shared stream as the plan reads
from math import comb as _c
den0 = 1
for _, n, k in rows: den0 *= _c(n, k)
# scale all weights to integers over common denominator
iw = [int(v * den0) for v in w]
assert all(Fraction(a, den0) == b for a, b in zip(iw, w)), 'scale'
rng = Random(886)
res = {}
for odds in (1, 4):
    cdf = list(accumulate(v * odds ** j for j, v in enumerate(iw)))
    calls = 0
    for _ in range(200):
        x = bisect_right(cdf, rng.randrange(cdf[-1]))
        calls += x >= cut
    res[odds] = calls
print('seeded calls (null, plant)', res[1], res[4])
# how seed-dependent: chance the gate bounds would fail on an arbitrary seed
from math import comb
def binom_tail(n, p, lo, hi):
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(lo, hi + 1))
pn, pp = float(null_p), float(plant_p)
print('P(null calls <=16) %.6f ; P(plant calls >=160) %.6f' % (binom_tail(200, pn, 0, 16), binom_tail(200, pp, 160, 200)))
with open(os.path.join(out, 'controls_recount.csv'), 'w') as f:
    wr = csv.writer(f); wr.writerow(['odds', 'cutoff', 'calls', 'exact_probability'])
    wr.writerow([1, cut, res[1], '%.10f' % float(null_p)]); wr.writerow([4, cut, res[4], '%.10f' % float(plant_p)])
