"""Exploratory, not deciding: how often the planted gate of T1624 passes.

A planted copy is counted as passing when its D is above the 99th percentile of the manuscript-position
null, which stands in for the copy's own null.

usage: t1641_power.py <dl> <out.json>
"""
import json
import math
import os
import random
import sys

import t1641_final as F
import t1641_recount as R

COPIES = 4000


def main(dl, out):
    toks = R.midline(F.load(os.path.join(dl, "ivtff", "IT2a-n.txt")))
    pairs = F.twins(toks)
    res = {}
    for fam in R.FAMILIES:
        cells = R.cells_of(toks, pairs[fam])
        every = [t for _, a, b in cells for t in a + b]
        p = 0.03 / (math.fsum(1 / (n - 1) if i < n - 2 else 0.0 for i, n in every) / len(every))
        q99 = sorted(R.Null(R.values(cells)).draws())[9899]
        rng = random.Random(f"1641:power:{fam}")
        above = 0
        for _ in range(COPIES):
            copy = []
            for _, a, b in cells:
                pool = a + b
                rng.shuffle(pool)
                moved = [(i + 1, n) if i < n - 2 and rng.random() < p else (i, n) for i, n in pool[:len(a)]]
                copy.append(([R.right(t) for t in moved], [R.right(t) for t in pool[len(a):]]))
            above += R.stat(copy) > q99
        rate = above / COPIES
        gate = sum(math.comb(20, k) * rate ** k * (1 - rate) ** (20 - k) for k in (18, 19, 20))
        res[fam] = {"q99": round(q99, 4), "copy_pass_rate": round(rate, 3), "gate_pass_rate": round(gate, 3)}
    with open(out, "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps(res))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
