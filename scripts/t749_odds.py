"""Conditional planted tables and whole-page uncertainty intervals."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from math import fsum, inf, isclose, isnan, log, nan
from random import Random

import numpy as np

import t735_lines as old
import t744_shared as law
from t735_lines import check


def margins(cell):
    a, b, c, d = cell
    return a+b+c+d, a+b, a+c


def cells(n, h, m, k):
    return k, h-k, m-k, n-h-m+k


@lru_cache(maxsize=None)
def distribution(n, h, m, odds):
    return law.tilt((n, h, m), log(odds))


def plant(frame, rng):
    result = {}
    for key, counts in frame.items():
        k, p = zip(*distribution(*counts, 1.5))
        result[key] = cells(*counts, rng.choices(k, weights=p)[0])
        check(margins(result[key]) == tuple(counts), "stratum margins")
    return result


def null_counts(frame):
    total = []
    for record in frame.values():
        n, h, m = margins(record)
        law0 = distribution(n, h, m, 1.)
        mu = fsum(k*p for k, p in law0)
        check(isclose(mu, h*m/n, abs_tol=1e-13), "conditional null count")
        left = fsum(p*k*(n-h-m+k) for k, p in law0)
        right = fsum(p*(h-k)*(m-k) for k, p in law0)
        check(isclose(left, right, abs_tol=1e-13), "conditional null cross-products")
        total.append(mu)
    return fsum(total)


@lru_cache(maxsize=None)
def draws(n):
    rng = Random(749)
    return np.array([rng.choices(range(n), k=n) for _ in range(2000)])


def estimate(frame):
    pages = defaultdict(lambda: [0., 0.])
    for (page, _), (a, b, c, d) in frame.items():
        n = a+b+c+d
        pages[page][0] += a*d/n
        pages[page][1] += b*c/n
    if not pages:
        return nan, nan, nan, 2000
    values = np.asarray(list(pages.values()))
    idx = draws(len(values))
    totals = values[idx].sum(axis=1)
    check(np.allclose(totals[0], [fsum(values[i, j] for i in idx[0]) for j in range(2)]),
          "page multiplicity")
    with np.errstate(invalid="ignore", divide="ignore"):
        x, y = values.sum(axis=0)
        point = x/y
        ratios = totals[:, 0]/totals[:, 1]
    if not isnan(point):
        check(isclose(point, old.groups.gaps.mh(frame.values()), rel_tol=1e-12), "T680 odds")
    good = np.sort(ratios[~np.isnan(ratios)])
    lo, hi = (old.percentile(good, q) for q in (.025, .975)) if len(good) else (nan, nan)
    return point, lo, hi, 2000-len(good)


def call(detections, intervals):
    if min(detections) < 16:
        return "untestable"
    if all(lo > 1 for _, lo, *_ in intervals):
        return "lexical"
    if all(lo <= 1 <= hi < 1.5 for _, lo, hi, *_ in intervals):
        return "ink only"
    return "mixed"


def fixture(fault):
    # Enumerate every mark set. Double-check both the null and planted laws.
    options = list(combinations(range(6), 3))
    overlaps = Counter(len({0, 1}.intersection(s)) for s in options)
    for odds in (1., 1.5):
        norm = sum(n*odds**k for k, n in overlaps.items())
        mass = distribution(6, 2, 3, odds+(fault == "mass"))
        check(all(isclose(p, overlaps[k]*odds**k/norm) for k, p in mass), "conditional probability")
    records = {("x", 0): (4, 2, 1, 3), ("x", 1): (1, 1, 1, 2 if fault != "odds" else 1)}
    check(np.allclose(estimate(records), (4, 4, 4, 0)), "known MH odds")
    check(isclose(null_counts(records), 3.8), "null mean")
    page = "q" if fault != "page" else "p"
    mixed = {("p", 0): (0, 2, 2, 0), (page, 1): (3, 1, 1, 3)}
    check(np.allclose(estimate(mixed), (1, 0, 9, 0)), "bootstrap page weights")
    check(estimate({("p", 0): (1, 0, 0, 1)})[:3] == (inf, inf, inf)
          and estimate({("p", 0): (0, 0, 0, 1)})[-1] == 2000, "zero denominator")
    high, touch = (2, 1.01, 3), (1, .9, 1.49)
    both = [16, 16]
    check(call([16, 15], []) == "untestable" and call(both, [high]*2) == "lexical"
          and call(both, [touch]*2) == "ink only" and call(both, [high, touch]) == "mixed"
          and call(both, [(1, 1, 1.5 if fault != "edge" else 1.49)]*2) == "mixed", "decision cutoffs")
