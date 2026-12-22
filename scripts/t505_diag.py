"""Exploratory: T505 edge excess split by whether the next word starts with a core glyph. Usage: t505_diag.py WT"""
import json, sys, random
from pathlib import Path
wt = Path(sys.argv[1]); sys.path.insert(0, str(wt / "scripts")); sys.dont_write_bytecode = True
import gates as G
core = {"k", "t", "p", "f", "ckh", "cth", "cph", "cfh", "ch", "sh", "e"}
for name, d, stem in (("k0 A", "t501", "indep_s05_A"), ("k1 A", "t505", "k100_A"), ("k0 B", "t501", "indep_s05_B"), ("k1 B", "t505", "k100_B")):
    L = [[tuple(w) for w in json.loads(x)] for x in open(wt / "results" / d / f"{stem}.lines.jsonl")]
    p = G.edge_pairs(L)
    for label, sel in (("core-initial", True), ("other", False)):
        q = [(a, b) for a, b in p if (b in core) == sel]
        rnd = random.Random(0); ys = [b for _, b in q]
        null = sum(G._mi(list(zip((a for a, _ in q), rnd.sample(ys, len(ys))))) for _ in range(20)) / 20
        print(name, label, f"share {len(q) / len(p):.2f} excess {G._mi(q) - null:+.3f}")
