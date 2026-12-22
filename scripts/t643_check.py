"""Verify the counts by placing distinct middle lines left to right."""
from collections import Counter
from fractions import Fraction
from math import factorial
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t643_order as study


def labeled(p):
    if len(p) < 5:
        return {(p.count("qc"), p.count("cq")): 1}
    left = tuple(p[2:-1].count(g) for g in "qco")
    states = {(left, p[1], int(p[:2] == "qc"), int(p[:2] == "cq")): 1}
    for _ in range(len(p)-3):
        following = Counter()
        for (available, prev, f, r), weight in states.items():
            for i, mult in enumerate(available):
                if mult:
                    rest = list(available)
                    rest[i] -= 1
                    g = "qco"[i]
                    following[tuple(rest), g, f+(prev+g == "qc"), r+(prev+g == "cq")] += weight*mult
        states = following
    out = Counter()
    for (_, prev, f, r), n in states.items():
        out[f+(prev+p[-1] == "qc"), r+(prev+p[-1] == "cq")] += n
    if sum(out.values()) != factorial(len(p)-3):
        raise ValueError("wrong number of distinct permutations")
    return out


def check(paras, mutate):
    forward, diff = {0: 1}, {0: 1}
    for p in paras:
        distinct = labeled(p)
        compact = study.ex.distribution(p)
        if mutate:
            distinct = dict(distinct)
            distinct[0, 0] = distinct.get((0, 0), 0) + 1
        if set(distinct) != set(compact) or any(
                v*sum(compact.values()) != compact[k]*sum(distinct.values()) for k, v in distinct.items()):
            raise ValueError("distinct and collapsed line orders disagree")
        for margin, direction in ((forward, False), (diff, True)):
            nxt = Counter()
            for (f, r), n in distinct.items():
                for old, m in margin.items():
                    nxt[old+f-r*direction] += m*n
            margin.clear()
            margin.update(nxt)
    f, r = sum(p.count("qc") for p in paras), sum(p.count("cq") for p in paras)
    pf = Fraction(sum(n for k, n in forward.items() if k >= f), sum(forward.values()))
    pd = Fraction(sum(n for k, n in diff.items() if k >= f-r), sum(diff.values()))
    dist = study.ex.joint(paras)
    if (pf, pd) != study.call((f, r), study.tails(dist))[:2] or study.ex.totals(paras) != (f, r):
        raise ValueError("pooled counts or probabilities disagree")
    means = [sum(k[i]*n for k, n in dist.items())/sum(dist.values()) for i in (0, 1)]
    return f, r, means


if __name__ == "__main__":
    for name in ("ZL3b", "IT2a"):
        parts = study.load(Path(sys.argv[1]) / "voynich_20261028/data" / f"{name}-n.txt")
        f, r, (ef, er) = check(parts["A"] + parts["B"], "--mutate=mass" in sys.argv)
        print(f"| {name} | {f} | {ef:.3f} | {r} | {er:.3f} |")
