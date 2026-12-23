"""Exploratory, run after the results: exact within-cell O/E and more reference seeds.

Usage: t1283_explore.py OUT.json
"""
import json, random, runpy, sys
from collections import Counter
from pathlib import Path

out = Path(sys.argv[1])
sys.argv = sys.argv[:2]
c = runpy.run_path(str(Path(__file__).resolve().parent / "t1283_convention.py"), run_name="conv")
SEEDS = 10


def exact_oe(prs):
    exp = 0
    for cell in c["cells_of"](prs):
        right = Counter(p[1] for p in cell)
        exp += sum(right[p[0]] for p in cell) / len(cell)
    return sum(p[0] == p[1] for p in prs) / exp


result = {}
for name, f in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
    p = c["pairs"](c["DATA"] / f)
    gap = p["gap"]
    gpages = {x[2] for x in gap}
    onpage = {k: [x for x in p[k] if x[2] in gpages] for k in ("space", "break")}
    need = Counter((x[2], x[3]) for x in gap)
    r = {"gap_oe_exact": exact_oe(gap), "space_oe_exact": exact_oe(onpage["space"]),
         "break_oe_exact": exact_oe(onpage["break"])}
    for kind, labels in (("space", (("p5", 0.05), ("median", 0.5))),
                         ("break", (("median", 0.5), ("p95", 0.95)))):
        pool = {(x[0][2], x[0][3]): x for x in c["cells_of"](onpage[kind])}
        values = {label: [] for label, _ in labels}
        for seed in range(SEEDS):
            rng = random.Random(f"{name}-{kind}-explore-{seed}")
            tally = Counter()
            zs = [c["zscore"](*c["junction"](c["draw"](need, pool, rng, tally), rng))
                  for _ in range(c["NSAMP"])]
            for label, q in labels:
                values[label].append(c["pct"](zs, q))
        for label, v in values.items():
            r[f"{kind}_{label}_seeds"] = v
    result[name] = r
out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
