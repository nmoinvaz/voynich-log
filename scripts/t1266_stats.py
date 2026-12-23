"""T1266: exact opening-pair test. Middle lines of each paragraph are permuted; first, second and last stay."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from math import factorial

KEEP = 2  # lines fixed at the head of a paragraph


@lru_cache(maxsize=None)
def paragraph_dist(na, nb, no, left, right):
    """Arrangements of na A, nb B, no other between left and right (0 A, 1 B, 2 other) by A->B count."""
    @lru_cache(maxsize=None)
    def walk(a, b, o, prev):
        if not (a or b or o):
            return (0, 1) if prev == 0 and right == 1 else (1,)
        out = []
        for t, have in enumerate((a, b, o)):
            if not have:
                continue
            sub = walk(a - (t == 0), b - (t == 1), o - (t == 2), t)
            shift = 1 if prev == 0 and t == 1 else 0
            if len(out) < len(sub) + shift:
                out.extend([0] * (len(sub) + shift - len(out)))
            for i, n in enumerate(sub):
                out[i + shift] += n
        return tuple(out)
    return walk(na, nb, no, left)


def key(paragraph, a, b):
    """(fixed A->B count, shuffle argument or None) for one paragraph."""
    kind = lambda c: 0 if c == a else 1 if c == b else 2
    n = len(paragraph)
    if n <= KEEP + 2:
        return sum(x == a and y == b for x, y in zip(paragraph, paragraph[1:])), None
    fixed = sum(x == a and y == b for x, y in zip(paragraph[:KEEP], paragraph[1:KEEP]))
    middle = Counter(kind(c) for c in paragraph[KEEP:-1])
    return fixed, (middle[0], middle[1], middle[2], kind(paragraph[KEEP - 1]), kind(paragraph[-1]))


def convolve(x, y):
    out = [0] * (len(x) + len(y) - 1)
    for i, u in enumerate(x):
        if u:
            for j, v in enumerate(y):
                out[i + j] += u * v
    return out


class Null:
    """Exact null distribution of one pair's count over a text."""

    def __init__(self, paragraphs, a, b):
        shift, groups = 0, Counter()
        for p in paragraphs:
            fixed, args = key(p, a, b)
            shift += fixed
            if args is not None:
                groups[args] += 1
        dist, total = [1], 1
        for args, times in groups.items():
            one = paragraph_dist(*args)
            for _ in range(times):
                dist = convolve(dist, one)
                total *= sum(one)
        self.dist = [0] * shift + dist
        self.total = total
        self.expected = Fraction(sum(i * n for i, n in enumerate(self.dist)), total)
        cum, self.cum = 0, []
        for n in self.dist:
            cum += n
            self.cum.append(cum)

    def lower(self, k):
        return self.cum[min(k, len(self.cum) - 1)] / self.total if k >= 0 else 0.0

    def upper(self, k):
        if k <= 0:
            return 1.0
        return (self.total - self.cum[min(k - 1, len(self.cum) - 1)]) / self.total

    def two_sided(self, k):
        return min(1.0, 2 * min(self.upper(k), self.lower(k)))


def observed(paragraphs):
    return Counter(pair for p in paragraphs for pair in zip(p, p[1:]))


def bh(ps):
    """Benjamini-Hochberg adjusted values."""
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, best = [1.0] * len(ps), 1.0
    for rank in range(len(ps), 0, -1):
        i = order[rank - 1]
        best = min(best, ps[i] * len(ps) / rank)
        out[i] = best
    return out
