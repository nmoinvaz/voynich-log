"""Spearman agreement under independent within-line exchanges of marks."""
from collections import defaultdict
from itertools import combinations
from math import comb
from random import Random

import numpy as np

DRAWS = 10000
PAIRS = 64


def ranks(values):
    """Twice the centered average ranks, keeping ties exact."""
    order = np.argsort(values, axis=1)
    sorted_values = np.take_along_axis(values, order, axis=1)
    change = sorted_values[:, 1:] != sorted_values[:, :-1]
    first = np.ones((len(values), 1), dtype=bool)
    pos = np.arange(values.shape[1], dtype=np.int32)
    left = np.maximum.accumulate(np.where(np.hstack((first, change)), pos, 0), axis=1)
    ends = np.where(np.hstack((change, first)), pos, len(pos))
    right = np.minimum.accumulate(ends[:, ::-1], axis=1)[:, ::-1]
    ranked = np.empty_like(order)
    np.put_along_axis(ranked, order, left+right+1-len(pos), axis=1)
    return ranked


def spearman(left, right):
    x, y = ranks(left), ranks(right)
    norm = (x*x).sum(axis=1)*(y*y).sum(axis=1)
    if x.shape[1] < 2 or np.any(norm == 0):
        raise ValueError("constant or insufficient ranks")
    return (x*y).sum(axis=1)/np.sqrt(norm)


def uniform(rng, bound, count):
    """Uniform integers below bound by rejecting any partial final block."""
    if bound < 1 or bound > 65536:
        raise ValueError("invalid sampling bound")
    limit = 65536 - 65536 % bound
    values = np.frombuffer(rng.randbytes(2*count), dtype="<u2").astype(np.int32)
    if limit < 65536:
        while True:
            bad = np.flatnonzero(values >= limit)
            if not len(bad):
                break
            values[bad] = np.frombuffer(rng.randbytes(2*len(bad)), dtype="<u2")
    return values % bound


def exchange(pairs, lengths, flags, rng, draws=DRAWS):
    """Choose a subset of each line's slots uniformly and pool counts by class."""
    grouped = defaultdict(list)
    fixed = np.zeros(PAIRS, dtype=np.int32)
    lo = 0
    for n in lengths:
        ids = pairs[lo:lo+n]
        m = int(flags[lo:lo+n].sum())
        lo += n
        if m == n:
            fixed += np.bincount(ids, minlength=PAIRS).astype(np.int32)
        elif m:
            grouped[n, m].append(ids)
    if lo != len(flags) or lo != len(pairs):
        raise ValueError("incomplete gap inventory")
    result = np.tile(fixed, (draws, 1))
    for (n, m), lines in sorted(grouped.items()):
        # Choose the smaller of the marked and unmarked subsets.
        width = min(m, n-m)
        size = comb(n, width)
        sign = -1 if m*2 > n else 1
        if sign < 0:
            result += np.bincount(np.concatenate(lines), minlength=PAIRS).astype(np.int32)
        choices = np.array(list(combinations(range(n), width)), dtype=np.int32) if size <= 65536 else None
        # Bound temporary storage while sampling many short lines together.
        batch = max(1, 1500000 // (draws*width))
        for start in range(0, len(lines), batch):
            block = np.asarray(lines[start:start+batch], dtype=np.int32)
            k = len(block)
            if choices is None:
                slots = np.array([rng.sample(range(n), width) for _ in range(draws*k)], dtype=np.int32)
            else:
                slots = choices[uniform(rng, size, draws*k)]
            positions = slots.reshape(draws, k, width)
            positions += (np.arange(k, dtype=np.int32)*n)[None, :, None]
            classes = block.ravel()[positions]
            classes += (np.arange(draws, dtype=np.int32)*PAIRS)[:, None, None]
            totals = np.bincount(classes.ravel(), minlength=draws*PAIRS)
            result += sign*totals.reshape(draws, PAIRS).astype(np.int32)
    if not np.all(result.sum(axis=1) == flags.sum()) or result.min() < 0:
        raise ValueError("invalid exchanged counts")
    return result


def pvalue(value, null):
    return (1+np.count_nonzero(null >= value))/(1+len(null))


def test(samples):
    rng = Random(745)
    counts, rates = [], []
    for pairs, lengths, flags in samples:
        n = np.bincount(pairs, minlength=PAIRS)
        k = np.bincount(pairs[flags], minlength=PAIRS)
        simulated = exchange(pairs, lengths, flags, rng)
        counts.append((k, n))
        rates.append(np.vstack((k, simulated))/np.maximum(1, n))
    use = np.minimum(counts[0][1], counts[1][1]) >= 30
    values = spearman(*(v[:, use] for v in rates))
    return counts, use, values[0], values[1:], pvalue(values[0], values[1:])


def fixture(fault):
    x = np.array([[1, 1, 3, 7], [2, 1, 4, 3]])
    y = np.array([[7, 7, 5, 1], [1, 2, 3, 4]])
    if fault == "rank":
        x[0, 1] += 1
    if not np.allclose(spearman(x, y), [-1., .6], atol=1e-14, rtol=0):
        raise ValueError("rank check failed")
    pairs = np.arange(8)
    flags = np.array([1, 1, 0, 0, 1, 0, 1, 1], dtype=bool)
    blocks = [3, 3, 2] if fault != "line" else [6, 2]
    null = exchange(pairs, blocks, flags, Random(745))
    if (not np.all(null[:, :3].sum(axis=1) == 2) or not np.all(null[:, 3:6].sum(axis=1) == 1)
            or not np.all(null[:, 6:8] == 1) or not np.all(null[:, 8:] == 0)):
        raise ValueError("line totals failed")
    expected = np.array([2/3]*3+[1/3]*3+[1]*2)
    if max(abs(null[:, :8].mean(axis=0)-expected)) > .03:
        raise ValueError("slot probabilities failed")
    if pvalue(.5 if fault != "tail" else .51, np.array([-.2, .5, .6])) != .75:
        raise ValueError("inclusive upper tail failed")
