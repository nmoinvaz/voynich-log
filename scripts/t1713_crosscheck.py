"""T1713: r again from T1663's and T1679's committed per-cell z, without the T1713 scorer.

It applies their cell floors, so it must match the score's `cell_floors_of_t1663_t1679` reading.

Usage: t1713_crosscheck.py
"""
import json
import math
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"


def load(task, kind, name):
    return json.loads((RESULTS / task / f"{kind}_{name}.json").read_text(encoding="utf-8"))


def pages(task, name, kinds, sign):
    """page -> (z, tokens) from the task's cells of `kinds`."""
    margins = {(c["page"], c["pair"]): c for c in load(task, "cells", name)["cells"]}
    rows = {}
    for c in load(task, "score", name)["cells"]:
        if c["pair"] in kinds:
            m = margins[c["page"], c["pair"]]
            row = rows.setdefault(c["page"], [0.0, 0.0, 0])
            row[0] += sign * c["z"] * math.sqrt(m["V"])
            row[1] += m["V"]
            row[2] += m["tokens"]
    return {page: (top / math.sqrt(v), n) for page, (top, v, n) in rows.items() if n >= 10}


def pearson(w, x, y):
    total = sum(w)
    mx = sum(a * b for a, b in zip(w, x)) / total
    my = sum(a * b for a, b in zip(w, y)) / total
    top = sum(c * (a - mx) * (b - my) for c, a, b in zip(w, x, y))
    return top / math.sqrt(sum(c * (a - mx) ** 2 for c, a in zip(w, x))
                           * sum(c * (b - my) ** 2 for c, b in zip(w, y)))


def main():
    out = {}
    for name in ("IT2a", "GC2a"):
        plume = pages("t1663", name, ("ch",), -1)  # T1663 counts ch; turned toward sh
        run = pages("t1679", name, ("e", "i"), 1)
        both = sorted(set(plume) & set(run))
        r = pearson([plume[p][1] + run[p][1] for p in both],
                    [plume[p][0] for p in both], [run[p][0] for p in both])
        score = load("t1713", "score", name)["not_deciding"]["cell_floors_of_t1663_t1679"]
        out[name] = {"pages": len(both), "r": round(r, 9), "score_pages": score["pages"],
                     "match": len(both) == score["pages"] and abs(r - score["observed"]) < 1e-9}
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
