"""T791, beside the gate: a third stratification that holds the line, on stand-in shapes and q only.

Usage: t791_linec.py GC2A TABLES
"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t791_shapes as t
table = json.loads(Path(sys.argv[2]).read_text())["GC"]
sh, _, _ = t.load(Path(sys.argv[1]).read_text(encoding="latin-1").splitlines(), table)
line = {"C": lambda u: u["line"]}
shapes = np.array([u["shape"] for u in sh])
q = np.array([u["q"] for u in sh], float)
b = t.ids(sh, t.STRATA["B"])
rate = (np.bincount(b, q) / np.bincount(b))[b]
cells = {"A": t.ids(sh, t.STRATA["A"]), "word": t.ids(sh, lambda u: u["word"]),
         "page": t.ids(sh, lambda u: u["page"]), "line": t.ids(sh, lambda u: u["line"])}
print("C line informative", t.informative(sh, line["C"]))
rng = np.random.default_rng(4)
designs = [t.Strata(t.ids(sh, t.STRATA["A"])), t.Strata(b), t.Strata(cells["line"])]
perms = [d.shuffles(rng) for d in designs]
for kind, runs in (("plant", 1000), ("correlated line", 200)):
    hit = np.array([[d.test(labels, y, p)[1] <= .05 for d, p in zip(designs, perms)]
                    for labels, y in (t.stand_in(sh, rng, shapes, rate, cells, kind) for _ in range(runs))])
    a, b_, c = hit.T
    print(f"{kind}, {runs} runs: A {a.sum()}, B {b_.sum()}, C {c.sum()}, A&B {(a & b_).sum()}, all three {(a & b_ & c).sum()}", flush=True)
