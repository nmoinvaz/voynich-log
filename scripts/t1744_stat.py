"""T1744: strata, cells, z, mean product, calibrated null, plants. Standard library only."""
import math
import random
from itertools import combinations
from operator import itemgetter, mul


def fifth_of(idx, n, mode, nall=None, aidx=None):
    if mode == 'D':
        return min(4, (5 * (idx - 1)) // (n - 2))
    if mode == 'E':
        return min(4, (5 * idx) // (n - 1))
    if mode == 'F':
        return min(4, (5 * (idx + 1)) // (n + 1))
    if mode == 'G':
        return min(4, (5 * aidx) // nall)
    if mode == 'H':
        return min(4, (5 * aidx) // (nall - 1))
    if mode == 'I':
        return min(4, (5 * (idx - 1) + 0) // (n - 1))
    if mode == 'A':
        return min(4, (5 * idx) // n)
    if mode == 'B':
        return min(4, int(5 * (idx + .5) / n))
    if mode == 'C':
        return min(4, (5 * (idx + 1) - 1) // n)
    raise ValueError(mode)


def build_cells(tokens, vmode='bin'):
    """tokens: list of dicts with lang, page, cls, twin, fifth, long (0/1).
    Returns sorted list of cell dicts (page, cls, twin, lang, O, E, V, z) with V >= 1."""
    strata = {}
    for t in tokens:
        k = (t['lang'], t['cls'], t['twin'], t['fifth'])
        s = strata.setdefault(k, [0, 0])
        s[0] += 1
        s[1] += t['long']
    cells = {}
    for t in tokens:
        k = (t['lang'], t['cls'], t['twin'], t['fifth'])
        N, K = strata[k]
        c = cells.setdefault((t['page'], t['cls'], t['twin'], t['lang']),
                             {'n': {}, 'O': 0})
        c['O'] += t['long']
        c['n'][k] = c['n'].get(k, 0) + 1
    out = []
    for key in sorted(cells):
        c = cells[key]
        E = V = 0.0
        for k in sorted(c['n']):
            n = c['n'][k]
            N, K = strata[k]
            p = K / N
            E += n * p
            if vmode == 'bin':
                V += n * p * (1 - p)
            else:
                V += n * p * (1 - p) * (N - n) / (N - 1) if N > 1 else 0.0
        if V >= 1:
            page, cls, twin, lang = key
            out.append({'page': page, 'cls': cls, 'twin': twin, 'lang': lang,
                        'O': c['O'], 'E': E, 'V': V, 'z': (c['O'] - E) / math.sqrt(V)})
    return out, strata


def pairs_of(cells):
    """Index pairs of cells: same page and class, distinct twins."""
    unit = {}
    for i, c in enumerate(cells):
        unit.setdefault((c['page'], c['cls']), []).append(i)
    pa, pb = [], []
    for k in sorted(unit):
        for a, b in combinations(unit[k], 2):
            pa.append(a)
            pb.append(b)
    return pa, pb, sorted(unit)


def mean_product(z, pa, pb):
    return sum(z[a] * z[b] for a, b in zip(pa, pb)) / len(pa)


def perm_getters(cells, pa, pb, draws, seed):
    """Per draw, itemgetters that read z through a permutation of each twin's cells within one
    Currier language."""
    groups = {}
    for i, c in enumerate(cells):
        groups.setdefault((c['twin'], c['lang']), []).append(i)
    keys = sorted(groups)
    rng = random.Random(seed)
    out = []
    n = len(cells)
    for _ in range(draws):
        perm = list(range(n))
        for k in keys:
            g = groups[k]
            if len(g) > 1:
                h = g[:]
                rng.shuffle(h)
                for src, dst in zip(h, g):
                    perm[dst] = src
        out.append((itemgetter(*[perm[a] for a in pa]), itemgetter(*[perm[b] for b in pb])))
    return out


def null_stats(z, getters, npairs):
    return [sum(map(mul, ga(z), gb(z))) / npairs for ga, gb in getters]


def p_value(stat, null):
    hits = sum(1 for v in null if v >= stat - 1e-9)
    return (1 + hits) / (len(null) + 1), hits


def plant_labels(tokens, leans, rng):
    """Redeal labels within each stratum keeping N and K; odds of the longer form times exp(lean).
    Returns new long labels aligned with tokens."""
    by = {}
    for idx, t in enumerate(tokens):
        by.setdefault((t['lang'], t['cls'], t['twin'], t['fifth']), []).append(idx)
    new = [0] * len(tokens)
    for k in sorted(by):
        idxs = by[k]
        K = sum(tokens[i]['long'] for i in idxs)
        if K == 0:
            continue
        if K == len(idxs):
            for i in idxs:
                new[i] = 1
            continue
        keys = []
        for i in idxs:
            w = math.exp(leans[i])
            u = rng.random()
            keys.append((math.log(u) / w, i))
        keys.sort(reverse=True)
        for _, i in keys[:K]:
            new[i] = 1
    return new


def z_from_labels(tokens, cells, labels):
    O = {}
    for t, lab in zip(tokens, labels):
        key = (t['page'], t['cls'], t['twin'], t['lang'])
        O[key] = O.get(key, 0) + lab
    return [(O.get((c['page'], c['cls'], c['twin'], c['lang']), 0) - c['E']) / math.sqrt(c['V'])
            for c in cells]


def lean_vector(tokens, kind, rng):
    """kind 'shared': +-.6 per page and class; 'indep': N(0,.6) per page, class and twin."""
    if kind == 'shared':
        keys = sorted({(t['page'], t['cls']) for t in tokens})
        d = {k: (.6 if rng.random() < .5 else -.6) for k in keys}
        return [d[(t['page'], t['cls'])] for t in tokens]
    keys = sorted({(t['page'], t['cls'], t['twin']) for t in tokens})
    d = {k: rng.gauss(0, .6) for k in keys}
    return [d[(t['page'], t['cls'], t['twin'])] for t in tokens]
