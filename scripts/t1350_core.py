"""Statistics for the T1350 recount: exact adjacent-opening test, BH, null control, plant gate."""
import math, random
from math import comb, factorial
from collections import Counter
from fractions import Fraction
from functools import lru_cache

def classes(blocks):
    c = Counter(o for b in blocks for o in b)
    return sorted(c, key=lambda k: (-c[k], k))[:11]

def code(blocks, top):
    s = set(top)
    return [[o if o in s else 'X' for o in b] for b in blocks]

def shuffled(blocks, rng):
    out = []
    for b in blocks:
        if len(b) > 4:
            m = b[2:-1]
            rng.shuffle(m)
            b = b[:2] + m + b[-1:]
        out.append(list(b))
    return out

@lru_cache(maxsize=None)
def blockdist(f0, f1, last, na, nb, no):
    """Distribution of the count of (a above b) over arrangements of the middle lines, by
    inclusion-exclusion on the chosen adjacencies. Kinds are 0=a, 1=b, 2=other."""
    def ways(a, b, j):
        if a < 0 or b < 0:
            return 0
        return factorial(a + b + j + no) // (factorial(a) * factorial(b) * factorial(j) * factorial(no))
    starts = (0, 1) if f1 == 0 else (0,)
    ends = (0, 1) if last == 1 else (0,)
    top = min(na, nb) + 2
    chosen = [0] * (top + 1)
    for k in range(top + 1):
        for s in starts:
            for e in ends:
                j = k - s - e
                if j >= 0:
                    chosen[k] += ways(na - j - e, nb - j - s, j)
    total = ways(na, nb, 0)
    d = [sum((-1) ** (k - x) * comb(k, x) * chosen[k] for k in range(x, top + 1)) / total
         for x in range(top + 1)]
    if f0 == 0 and f1 == 1:
        d = [0.0] + d
    while len(d) > 1 and d[-1] == 0.0:
        d.pop()
    return tuple(d)

def convolve(a, b):
    if len(b) > len(a):
        a, b = b, a
    out = [0.0] * (len(a) + len(b) - 1)
    for j, y in enumerate(b):
        if y:
            for i, x in enumerate(a):
                out[i + j] += x * y
    while len(out) > 1 and out[-1] < 1e-300:
        out.pop()
    return out

def kind(o, a, b):
    return 0 if o == a else 1 if o == b else 2

class Table:
    """Exact distributions and means for one text; depends only on the fixed lines and middle multisets."""
    def __init__(self, blocks):
        labels = sorted({o for b in blocks for o in b})
        self.pairs, self.mean, self.dist, self.hi, self.lo = [], {}, {}, {}, {}
        for a in labels:
            for b in labels:
                if a == b:
                    continue
                m = self.expect(blocks, a, b)
                if m >= 5:
                    self.pairs.append((a, b))
                    self.mean[a, b] = m
        for a, b in self.pairs:
            self.build(blocks, a, b)

    def build(self, blocks, a, b):
        const, d = 0, [1.0]
        for blk in blocks:
            if len(blk) <= 4:
                const += sum(blk[i] == a and blk[i + 1] == b for i in range(len(blk) - 1))
                continue
            mid = Counter(kind(o, a, b) for o in blk[2:-1])
            d = convolve(d, blockdist(kind(blk[0], a, b), kind(blk[1], a, b), kind(blk[-1], a, b),
                                      mid[0], mid[1], mid[2]))
        d = [0.0] * const + list(d)
        self.dist[a, b] = d
        hi = [0.0] * (len(d) + 1)
        for i in range(len(d) - 1, -1, -1):
            hi[i] = hi[i + 1] + d[i]
        lo, s = [], 0.0
        for v in d:
            s += v
            lo.append(s)
        self.hi[a, b], self.lo[a, b] = hi, lo

    @staticmethod
    def expect(blocks, a, b):
        total = Fraction(0)
        for blk in blocks:
            if len(blk) <= 4:
                total += sum(blk[i] == a and blk[i + 1] == b for i in range(len(blk) - 1))
                continue
            f0, f1, mid, last = blk[0], blk[1], blk[2:-1], blk[-1]
            n = len(mid)
            na, nb = mid.count(a), mid.count(b)
            total += (f0 == a and f1 == b)
            if f1 == a:
                total += Fraction(nb, n)
            if last == b:
                total += Fraction(na, n)
            total += Fraction((n - 1) * na * nb, n * (n - 1))
        return total

    def p(self, pair, obs):
        hi, lo = self.hi[pair], self.lo[pair]
        up = hi[obs] if obs < len(hi) else 0.0
        down = lo[min(obs, len(lo) - 1)]
        return min(1.0, 2 * min(up, down))

    def support(self, pair):
        d = self.dist[pair]
        return max(i for i, v in enumerate(d) if v > 0)

def observed(blocks):
    c = Counter()
    for b in blocks:
        c.update(zip(b, b[1:]))
    return c

def bh(ps, q=0.05):
    order = sorted(ps)
    m, cut = len(order), -1.0
    for i, p in enumerate(order, 1):
        if p <= q * i / m:
            cut = p
    return cut

def test(table, blocks):
    obs = observed(blocks)
    ps = {k: table.p(k, obs[k]) for k in table.pairs}
    cut = bh(ps.values()) if ps else -1.0
    rows = [dict(pair=k, obs=obs[k], mean=table.mean[k], p=ps[k], passed=ps[k] <= cut) for k in table.pairs]
    exc = [r for r in rows if r['passed'] and r['obs'] > r['mean']]
    dfc = [r for r in rows if r['passed'] and r['obs'] < r['mean']]
    for r in dfc:
        r['displaced'] = any(e['p'] < r['p'] and (e['pair'][0] == r['pair'][0] or e['pair'][1] == r['pair'][1])
                             for e in exc)
    return rows, exc, dfc

def draws(table, blocks, seed, n=20):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        obs = observed(shuffled(blocks, rng))
        out.append({k: (table.p(k, obs[k]), obs[k]) for k in table.pairs})
    return out

def clean(table, blocks, seed=665):
    return sum(bh([p for p, _ in d.values()]) < 0 for d in draws(table, blocks, seed))

def gate_common(table, blocks, factor=Fraction(17, 10), seed=658):
    """Blind reading: twenty shuffles shared by all pairs; the planted pair's p replaced."""
    ds = draws(table, blocks, seed)
    det = {}
    for k in table.pairs:
        t = math.floor(table.mean[k] * factor + Fraction(1, 2))
        n = 0
        if t <= table.support(k):
            pt = table.p(k, t)
            for d in ds:
                ps = [pt if j == k else p for j, (p, _) in d.items()]
                n += pt <= bh(ps)
        det[k] = n
    return det
