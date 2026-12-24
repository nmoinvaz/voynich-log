"""Mantel-Haenszel log odds ratio of the dotted i after a minim letter, its within-stratum
permutations, and copies with a planted ratio."""
import random
from bisect import bisect_right
from itertools import accumulate
from math import exp, inf, lgamma, log

from t1771_load import MINIM

SEED = 1771
DRAWS = 10000
CLOSE = 1e-12


def cells(units, minim=lambda u: u.prev in MINIM):
    """{(word, writer, book): [after minim, after other, dotted, dotted after minim]}"""
    table = {}
    for u in units:
        cell = table.setdefault((u.word, int(u.writer), u.book), [0, 0, 0, 0])
        after = minim(u)
        cell[0 if after else 1] += 1
        cell[2] += u.form
        cell[3] += u.form and after
    return table


def moving(cell):
    """Whether the stratum holds both classes and both forms."""
    n1, n0, dotted = cell[:3]
    return n1 > 0 and n0 > 0 and 0 < dotted < n1 + n0


def strata(units, minim=lambda u: u.prev in MINIM):
    table = cells(units, minim)
    return [tuple(table[k]) for k in sorted(table) if moving(table[k])]


def ratio(r, s):
    if r and s:
        return log(r / s)
    if r or s:
        return inf if r else -inf
    return None


def log_or(margins, counts):
    """margins: (after minim, after other, dotted) per stratum; counts: dotted after minim."""
    r = s = 0.0
    for (n1, n0, dotted), a in zip(margins, counts):
        r += a * (n0 - dotted + a) / (n1 + n0)
        s += (n1 - a) * (dotted - a) / (n1 + n0)
    return ratio(r, s)


def permutations(margins, seed=SEED, draws=DRAWS):
    """|log odds ratio| of each permutation of form within strata."""
    rng = random.Random(seed)
    cached = [(n1, n0, dotted, range(n1 + n0)) for n1, n0, dotted in margins]
    out = []
    for _ in range(draws):
        r = s = 0.0
        for n1, n0, dotted, places in cached:
            a = 0
            for place in rng.sample(places, dotted):
                a += place < n1
            r += a * (n0 - dotted + a) / (n1 + n0)
            s += (n1 - a) * (dotted - a) / (n1 + n0)
        value = ratio(r, s)
        out.append(inf if value is None else abs(value))
    return out


def extreme(null, observed):
    """Draws at or above the observed, and p."""
    above = sum(value >= abs(observed) - CLOSE for value in null)
    return above, (1 + above) / (1 + len(null))


def test(units, minim=lambda u: u.prev in MINIM, seed=SEED, draws=DRAWS):
    """units, strata that can move, units in them, after minim, dotted, log OR, above, draws, p"""
    used = strata(units, minim)
    margins = [c[:3] for c in used]
    observed = log_or(margins, [c[3] for c in used])
    head = [len(units), len(used), sum(n1 + n0 for n1, n0, _ in margins),
            sum(n1 for n1, _, _ in margins), sum(d for _, _, d in margins)]
    if observed is None:
        return head + [None, None, draws, None]
    above, p = extreme(permutations(margins, seed, draws), observed)
    return head + [observed, above, draws, p]


HEADER = ('test\tunits\tstrata that move\tunits in them\tafter minim\tdotted\tlog OR\t'
          'odds ratio\tat or above\tdraws\tp\n')


def row(name, result):
    units, used, inside, minim, dotted, observed, above, draws, p = result
    if observed is None:
        return f'{name}\t{units}\t{used}\t{inside}\t{minim}\t{dotted}\t\t\t\t{draws}\t\n'
    return (f'{name}\t{units}\t{used}\t{inside}\t{minim}\t{dotted}\t{observed:.4f}\t'
            f'{exp(min(observed, 700)):.4f}\t{above}\t{draws}\t{p:.6f}\n')


def noncentral(n1, n0, dotted, shift):
    """Lowest count and cumulative weights of dotted after minim, odds ratio exp(shift)."""
    low, high = max(0, dotted - n0), min(n1, dotted)
    logs = [shift * a - lgamma(a + 1) - lgamma(n1 - a + 1) - lgamma(dotted - a + 1)
            - lgamma(n0 - dotted + a + 1) for a in range(low, high + 1)]
    top = max(logs)
    return low, list(accumulate(exp(value - top) for value in logs))


def copies(margins, shift, count, seed=SEED):
    """Yield the log odds ratio of each copy with the margins kept."""
    tables = [noncentral(n1, n0, dotted, shift) for n1, n0, dotted in margins]
    for k in range(count):
        rng = random.Random(f'{seed} copy {shift:.2f} {k}')
        yield log_or(margins, [low + bisect_right(total, rng.random() * total[-1])
                               for low, total in tables])
