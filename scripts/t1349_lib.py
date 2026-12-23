"""Page-weighted excess information and interval helpers for the T1349 recount."""
import math
import random
from array import array
from collections import Counter

CLOG = [0.0] + [c * math.log(c) for c in range(1, 65536)]


def page_draws(pages, draws, seed):
    """Page multiplicities, one list per draw."""
    rng = random.Random(seed)
    out = []
    for _ in range(draws):
        w = [0] * len(pages)
        for _ in pages:
            w[rng.randrange(len(pages))] += 1
        out.append(w)
    return out


def pack(weights):
    """One integer per page, holding its multiplicity in every draw as 16-bit fields."""
    n = len(weights)
    return [int.from_bytes(array('H', [weights[d][p] for d in range(n)]).tobytes(), 'little')
            for p in range(len(weights[0]))]


def excess(obs, shuffles, packed, draws):
    """Excess mutual information per draw.

    obs is a list with one Counter of (x, y) pairs per page. shuffles is a list of such lists with the
    same margins. packed comes from pack(). The margins cancel, leaving (F_obs - mean F_shuf) / N.
    """
    signed = Counter()
    for table, weight in [(obs, len(shuffles))] + [(s, -1) for s in shuffles]:
        cells = {}
        for page, counts in enumerate(table):
            for cell, c in counts.items():
                cells.setdefault(cell, []).append((page, c))
        for sig in cells.values():
            signed[tuple(sig)] += weight
    acc = [0.0] * draws
    for sig, weight in signed.items():
        if not weight:
            continue
        total = 0
        for page, c in sig:
            total += c * packed[page]
        values = array('H')
        values.frombytes(total.to_bytes(2 * draws, 'little'))
        acc = [a + weight * CLOG[v] for a, v in zip(acc, values)]
    size = 0
    for page, counts in enumerate(obs):
        size += sum(counts.values()) * packed[page]
    sizes = array('H')
    sizes.frombytes(size.to_bytes(2 * draws, 'little'))
    return [a / len(shuffles) / n if n else 0.0 for a, n in zip(acc, sizes)]


def percentile(ordered, q):
    pos = q * (len(ordered) - 1)
    low = int(pos)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (pos - low)


def interval(values):
    ordered = sorted(values)
    return percentile(ordered, .025), percentile(ordered, .975)


def bound_se(values, times=200, seed=1349):
    """Spread of both bounds over resamples of the draws."""
    rng = random.Random(seed)
    lows, highs = [], []
    for _ in range(times):
        low, high = interval(rng.choices(values, k=len(values)))
        lows.append(low)
        highs.append(high)
    return sd(lows), sd(highs)


def sd(values):
    mean = sum(values) / len(values)
    return math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1))


def check_excess():
    """Weighted result on repeated pages against direct counting."""
    def direct(pairs):
        n = len(pairs)
        def entropy(items):
            return -sum(c / n * math.log(c / n) for c in Counter(items).values())
        return entropy([x for x, _ in pairs]) + entropy([y for _, y in pairs]) - entropy(pairs)

    pages = [[('a', 'x'), ('b', 'y'), ('a', 'y')], [('a', 'x'), ('c', 'x'), ('b', 'y')]]
    swapped = [[('a', 'y'), ('b', 'x'), ('a', 'y')], [('a', 'x'), ('c', 'y'), ('b', 'x')]]
    weights = [[2, 0], [1, 3]]
    got = excess([Counter(p) for p in pages], [[Counter(p) for p in swapped]], pack(weights), 2)
    for w, value in zip(weights, got):
        obs = [pair for p, k in enumerate(w) for pair in pages[p] * k]
        shuf = [pair for p, k in enumerate(w) for pair in swapped[p] * k]
        assert abs(value - (direct(obs) - direct(shuf))) < 1e-12
