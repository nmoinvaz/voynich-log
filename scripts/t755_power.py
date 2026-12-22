"""Page intervals and planted differences at aligned old divisions."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from math import inf, isclose, isnan, nan
from random import Random

import numpy as np
import t749_odds as stats
from t735_lines import check, percentile


@lru_cache(maxsize=None)
def draws(n):
    rng = Random(755)
    return np.array([rng.choices(range(n), k=n) for _ in range(2000)])


def estimate(records):
    pages = defaultdict(lambda: [0., 0.])
    for (page, _), (a, b, c, d) in records.items():
        n = a+b+c+d
        pages[page][0] += a*d/n
        pages[page][1] += b*c/n
    if not pages:
        return nan, nan, nan, 2000
    values = np.asarray(list(pages.values()))
    idx = draws(len(values))
    sums = values[idx].sum(axis=1)
    check(np.allclose(sums[0], [sum(values[i, j] for i in idx[0]) for j in range(2)]), "page weights")
    with np.errstate(invalid="ignore", divide="ignore"):
        x, y = values.sum(axis=0)
        point = x/y
        ratios = sums[:, 0]/sums[:, 1]
    check(isnan(point) or isclose(point, stats.old.groups.gaps.mh(records.values()), rel_tol=1e-12),
          "T680 odds")
    valid = np.sort(ratios[~np.isnan(ratios)])
    lo, hi = (percentile(valid, q) for q in (.025, .975)) if len(valid) else (nan, nan)
    return point, lo, hi, 2000-len(valid)


def sample(frame, rng):
    out = {}
    for key, margin in frame.items():
        counts, weights = zip(*stats.distribution(*margin, 2.))
        k = rng.choices(counts, weights=weights)[0]
        out[key] = stats.cells(*margin, k)
        check(stats.margins(out[key]) == tuple(margin), "planted margins")
    return out


def call(hits, intervals):
    if min(hits) < 16:
        return "untestable"
    if all(lo > 1 for _, lo, *_ in intervals):
        return "old ambiguity"
    if all(lo <= 1 <= hi for _, lo, hi, *_ in intervals):
        return "not"
    return "mixed"


def fixture(fault):
    counts = Counter(len(set(s) & {0, 1}) for s in combinations(range(5), 2))
    for odds in (1., 2.):
        norm = sum(n*odds**k for k, n in counts.items())
        probs = stats.distribution(5, 2, 2, odds + (fault == "plant"))
        check(all(isclose(p, counts[k]*odds**k/norm) for k, p in probs), "conditional probability")
    page = "p" if fault == "page" else "q"
    records = {("p", 0): (0, 2, 2, 0), (page, 1): (3, 1, 1, 3)}
    check(np.allclose(estimate(records), (1, 0, 9, 0)), "bootstrap page weights")
    check(estimate({("p", 0): (1, 0, 0, 1)})[:3] == (inf, inf, inf)
          and estimate({("p", 0): (0, 0, 0, 1)})[-1] == 2000, "zero denominators")
    one = {("p", 0): (4, 2, 1, 3), ("p", 1): (1, 1, 1, 2-int(fault == "odds"))}
    check(np.allclose(estimate(one), (4, 4, 4, 0)), "known odds")
    check(isclose(stats.null_counts(one), 3.8), "null expectation")
    high = (2, 1.1, 3)
    touch = (2, 1.1 if fault == "edge" else 1., 3)
    check(call([15, 16], []) == "untestable" and call([16]*2, [high]*2) == "old ambiguity"
          and call([16]*2, [touch]*2) == "not" and call([16]*2, [touch, high]) == "mixed",
          "decision cutoffs")
