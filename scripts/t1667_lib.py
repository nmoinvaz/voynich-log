"""T1667: turn and inner pairs by page, their null draws and the page bootstrap of R. Wraps t1665_lib."""
import collections
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1665_lib as base  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "results" / "t1667"
SEED, DRAWS, BOOT_SEED, BOOTS = 1667, 1000, 16671, 1000


def inner_slots(L):
    """Page -> (line, position) of each readable word at neither line edge."""
    out = collections.defaultdict(list)
    for i, (_, pg, ws, _, _, _) in enumerate(L):
        out[pg] += [(i, j) for j in range(1, len(ws) - 1) if ws[j]]
    return out


def inner_pairs(L):
    return [(i, j) for i, (_, _, ws, _, _, _) in enumerate(L)
            for j in range(1, len(ws) - 2) if ws[j] and ws[j + 1]]


def pairs(L):
    """Page -> {'turn': [(a, b, p, locus)], 'inner': [(a, b, p, p_literal, locus)]}."""
    out = {l[1]: {"turn": [], "inner": []} for l in L}
    T = base.turns(L)
    for i, p in zip(T, base.null_probs(L, T, str.__eq__)):
        out[L[i][1]]["turn"].append((L[i][2][-1], L[i + 1][2][0], p, L[i][3]))
    pool = inner_slots(L)
    words = {pg: collections.Counter(L[i][2][j] for i, j in s) for pg, s in pool.items()}
    for i, j in inner_pairs(L):
        pg, a, b = L[i][1], L[i][2][j], L[i][2][j + 1]
        n, c, same = len(pool[pg]), words[pg][a], a == b
        p = (c - 1 - same) / (n - 2) if n > 2 else float(same)
        out[pg]["inner"].append((a, b, p, (c - same) / (n - 1), L[i][3]))
    return {pg: v for pg, v in out.items() if v["turn"] or v["inner"]}


def mean_draws(ps, r):
    """Mean of DRAWS counts from the sum of independent Bernoulli(p)."""
    dist = [1.0]
    for p in ps:
        if not p:
            continue
        dist.append(0.0)
        for k in range(len(dist) - 1, 0, -1):
            dist[k] = dist[k] * (1 - p) + dist[k - 1] * p
        dist[0] *= 1 - p
    if len(dist) == 1:
        return 0.0
    return sum(r.choices(range(len(dist)), weights=dist, k=DRAWS)) / DRAWS


def table(L, literal=False):
    """Per page (O_turn, E_turn, O_inner, E_inner), pages in loader order."""
    rt, ri = random.Random(SEED), random.Random(SEED)
    return [(sum(a == b for a, b, *_ in v["turn"]), mean_draws([x[2] for x in v["turn"]], rt),
             sum(a == b for a, b, *_ in v["inner"]), mean_draws([x[3 if literal else 2] for x in v["inner"]], ri))
            for v in pairs(L).values()]


def ratio(ot, et, oi, ei):
    return (ot / et) / (oi / ei) if et and ei and oi else math.inf


def measure(L, literal=False):
    """Totals, both O/E, R and its 95% percentile interval over resampled pages."""
    rows = table(L, literal)
    cols = list(zip(*rows))
    ot, et, oi, ei = (math.fsum(c) for c in cols)
    r, n = random.Random(BOOT_SEED), range(len(rows))
    rs = []
    for _ in range(BOOTS):
        idx = r.choices(n, k=len(rows))
        rs.append(ratio(*(sum(map(c.__getitem__, idx)) for c in cols)))
    rs.sort()
    fin = lambda x: x if math.isfinite(x) else "inf"
    return {"pages": len(rows), "O_turn": int(ot), "E_turn": et, "O_inner": int(oi), "E_inner": ei,
            "OE_turn": ot / et if et else None, "OE_inner": oi / ei if ei else None,
            "R": fin(ratio(ot, et, oi, ei)), "lo": fin(rs[25]), "hi": fin(rs[974])}


def lo(m):
    return float(m["lo"])


def hi(m):
    return float(m["hi"])


def shuffled(L, r):
    """Copy with the pooled first words and the inner words each shuffled within the page."""
    out = base.shuffled_firsts(L, r)
    for slots in inner_slots(L).values():
        words = [L[i][2][j] for i, j in slots]
        r.shuffle(words)
        for (i, j), w in zip(slots, words):
            out[i][2][j] = w
    return out
