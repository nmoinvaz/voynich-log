"""Exploratory: exact upper p of each hand 1 quire's total, with no draws (ZL3b, reviewed conventions)."""
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

spec = importlib.util.spec_from_file_location("rc", Path(__file__).resolve().parent / "t1327_recount.py")
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)


def paragraph(p):
    """{total: probability} over uniform orders of the middle lines."""
    if len(p) < 5:
        return {rc.total(p): 1.0}
    mid = Counter(p[2:-1])
    kinds = sorted(mid)

    @lru_cache(maxsize=None)
    def rest(left, last):
        n = sum(left)
        if not n:
            return ((rc.any_hit(last, p[-1]), 1.0),)
        out = defaultdict(float)
        for i, m in enumerate(left):
            if m:
                after = left[:i] + (m - 1,) + left[i + 1:]
                for t, q in rest(after, kinds[i]):
                    out[t + rc.any_hit(last, kinds[i])] += q * m / n
        return tuple(out.items())

    head = rc.total(p[:2])
    return {head + t: q for t, q in rest(tuple(mid[k] for k in kinds), p[1])}


def main():
    pages = rc.load("ZL3b-n.txt", frozenset(rc.ALL))
    out = {}
    for quire in "ABCDFG":
        pars = [p for _, head, ps in pages for p in ps
                if head.get("H") == "1" and head.get("I") == "H" and head["Q"] == quire]
        dist = {0: 1.0}
        for p in pars:
            new = defaultdict(float)
            for t, q in paragraph(p).items():
                for u, r in dist.items():
                    new[t + u] += q * r
            dist = new
        seen = sum(map(rc.total, pars))
        out[quire] = {"O": seen, "E": sum(t * q for t, q in dist.items()),
                      "p": sum(q for t, q in dist.items() if t >= seen)}
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(out)


if __name__ == "__main__":
    main()
