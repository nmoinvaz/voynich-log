"""T1108: the bootstrap rule as T772's plan words it (Random(772), pages drawn with replacement, 2,000 draws,
percentile ranks 50 and 1950 of the sorted ratios), on my own units. Check only; own-seed results are the primary.
usage: t1108_replay.py IVTFF_DIR OUT_DIR"""
import sys, os, json
from random import Random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1108_recount as R

ivtff, out = sys.argv[1:3]
res = {}
for rd, fn in (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
    v = dict(R.DEFAULT)
    pages, order = R.load(os.path.join(ivtff, fn), v)
    units, _ = R.build_units(pages, order, v)
    pg = sorted({u["folio"] for u in units})
    for name, hc in (("page", False), ("class", True)):
        Ep, Op = R.exact_E(units, "restart", hc), R.per_page_O(units, "restart")
        rng = Random(772)
        vals = []
        for _ in range(2000):
            pick = rng.choices(pg, k=len(pg))
            vals.append(sum(Op.get(p, 0) for p in pick) / sum(Ep.get(p, 0.0) for p in pick))
        vals.sort()
        res[f"{rd}.{name}"] = [vals[int(.025 * 2000)], vals[int(.975 * 2000) - 1]]
json.dump(res, open(os.path.join(out, "replay_seed772.json"), "w"), indent=1, sort_keys=True)
print(json.dumps(res, indent=1))
