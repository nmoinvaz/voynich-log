"""Whole-page resampling with the original within-page shuffled partners."""
from collections import Counter
from math import isclose, log
from random import Random
from unittest.mock import patch

import numpy as np


class Capture(Random):
    def shuffle(self, values):
        super().shuffle(values)
        self.out.extend(values)


def weighted(pairs, pages, shuffled, index, weights, repeats, mutation=""):
    """Compute excess MI for each vector of page multiplicities."""
    order = {p: i for i, p in enumerate(dict.fromkeys(pages))}
    ids = sorted(range(len(pages)), key=lambda i: order[pages[i]])
    x, y = zip(*pairs)
    a = {g: i for i, g in enumerate(dict.fromkeys(x))}
    b = {g: i for i, g in enumerate(dict.fromkeys(y))}
    stride = len(a)*len(b)
    positions = np.array([index[pages[i]]*stride + a[x[i]]*len(b) for i in ids])
    ys = [b[y[i]] for i in ids] + [b[v] for v in shuffled]
    encoded = np.asarray(ys).reshape(repeats+1, -1) + positions
    mass = weights @ np.bincount([index[p] for p in pages], minlength=len(index))
    if np.min(mass) <= 0 or np.max(mass) >= 2**24:
        raise ValueError("invalid bootstrap mass")
    n = np.arange(int(np.max(mass))+1, dtype=float)
    lookup = n*np.log(np.maximum(n, 1))
    # The marginal terms cancel because every shuffle preserves them on each page.
    excess = np.zeros(len(weights))
    for j, codes in enumerate(encoded):
        counts = np.bincount(codes, minlength=len(index)*stride).reshape(len(index), stride)
        dense = np.ascontiguousarray(counts[:, counts.any(axis=0)], dtype=np.float32)
        sums = weights @ dense
        h = lookup[sums.astype(np.int32)].sum(axis=1)
        excess += h if j == 0 else -h/repeats
    return excess / mass * (2 if mutation == "weights" else 1)


def sample(G, units, index, weights, seeds):
    """Keep the original page-specific permutations attached to the sampled pages."""
    source = G.excess_page
    result = []

    def capture(pairs, pages, rng):
        rng.out = []
        observed = source(pairs, pages, rng)
        draws = weighted(pairs, pages, rng.out, index, weights, G.Q.NPERM)
        if not isclose(observed, draws[0], abs_tol=1e-10):
            raise ValueError("original excess MI differs")
        parts.append(draws)
        return observed

    with patch.object(G, "excess_page", capture):
        for seed in seeds:
            parts = []
            direct, _ = G.ee(units, Capture(seed))
            ratios = parts[0]/parts[1]
            if not isclose(direct, ratios[0], abs_tol=1e-10) or not np.isfinite(ratios).all():
                raise ValueError("T369 ratio mismatch")
            result.append(ratios)
    return np.mean(result, axis=0)


def design(pages):
    index = {p: i for i, p in enumerate(sorted(set(pages)))}
    n = len(index)
    sample = np.random.default_rng(709).integers(n, size=(2000, n))
    return index, np.array([[1]*n] + [np.bincount(r, minlength=n) for r in sample], dtype=np.float32)


def interval(draws):
    return draws[0], *np.percentile(draws[1:], [2.5, 97.5])


def fixture(mutation):
    def direct(pairs):
        n = len(pairs)
        x, y = map(Counter, zip(*pairs))
        return sum(m/n*log(n*m/(x[a]*y[b])) for (a, b), m in Counter(pairs).items())

    pairs = [(0, 1), (1, 0), (0, 1), (1, 0)]
    permuted = [(0, 0), (1, 1), (0, 1), (1, 0)]
    weights = np.array([[1, 1], [2, 1], [0, 3]], dtype=np.float32)
    scores = weighted(pairs, "aabb", [0, 1, 1, 0], {"a": 0, "b": 1}, weights, 1, mutation)
    for (a, b), score in zip(weights.astype(int), scores):
        expected = direct(pairs[:2]*a+pairs[2:]*b) - direct(permuted[:2]*a+permuted[2:]*b)
        if not isclose(score, expected, abs_tol=1e-12):
            raise ValueError("repeated-page calculation failed")
