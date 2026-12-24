"""T1778: T1774's statistic, returning U_g for each glyph, and the glyph-by-glyph match."""
import collections, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1774_stat as T  # noqa: E402

BARS = dict(model=(.6, .5), positive=(.8, .7))  # (rho, J)


def per_glyph(lines, seed):
    """The loop of T.measure(), keeping the glyph names. Checked against measure() itself."""
    rng = random.Random(seed)
    by = collections.defaultdict(list)
    for line in lines:
        by[None] += [(a[-1], b[0]) for a, b in zip(line, line[1:])]
        for w in line:
            for i in range(1, len(w) - 1): by[w[i]].append((w[i - 1], w[i + 1]))
    vals = {m: T.u(p, rng) for m, p in by.items() if len(p) >= T.N}
    space = vals.pop(None, None)
    glyphs = {g: v for g, v in vals.items() if v is not None}
    want = T.measure(lines, seed)
    assert (space, len(glyphs)) == (want["u_space"], want["eligible"])
    assert sum(v < space for v in glyphs.values()) == want["below"]
    return dict(u_space=space, U=glyphs)


def median_of(runs):
    """runs: per_glyph() results at each statistic seed."""
    mid = lambda xs: sorted(xs)[len(xs) // 2]
    return dict(u_space=mid([r["u_space"] for r in runs]), U={g: mid([r["U"][g] for r in runs]) for g in runs[0]["U"]})


def ranks(xs):
    order = sorted(xs)
    return [order.index(x) + (order.count(x) - 1) / 2 for x in xs]


def spearman(a, b):
    a, b = ranks(a), ranks(b)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** .5
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / den if den else None


def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 1.0


def compare(x, ref, bars):
    """x, ref: dict(u_space, U). The match of x against ref."""
    shared = sorted(set(x["U"]) & set(ref["U"]))
    low = lambda t, gs: {g for g in gs if t["U"][g] < t["u_space"]}
    rho = spearman([x["U"][g] for g in shared], [ref["U"][g] for g in shared]) if len(shared) >= 2 else None
    a, b = low(x, shared), low(ref, shared)
    j = jaccard(a, b)
    match = len(shared) >= 5 and rho is not None and rho >= bars[0] and j >= bars[1]
    return dict(shared=len(shared), rho=rho, J=j, J_own_sets=jaccard(low(x, x["U"]), low(ref, ref["U"])),
                below=sorted(a), ref_below=sorted(b), match=match)
