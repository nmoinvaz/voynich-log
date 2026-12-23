"""T1108: reseeded repeats of the interval and p values. usage: t1108_seeds.py IVTFF_DIR OUT_DIR READING"""
import sys, json, os, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1108_recount as R

ivtff, out, rd = sys.argv[1:4]
fn = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}[rd]
v = dict(R.DEFAULT)
pages, order = R.load(os.path.join(ivtff, fn), v)
units, _ = R.build_units(pages, order, v)
rows = []
for seed in range(2001, 2011):
    row = {"seed": seed}
    for name, key, hc in (("control_page", "opener", False), ("restart_page", "restart", False),
                          ("restart_class", "restart", True)):
        r = R.analyze(units, key, hc, seed)
        row[name] = dict(lo=r["lo"], hi=r["hi"], p=r["p"])
    rows.append(row)
res = dict(reading=rd, rows=rows, summary={})
for name in ("control_page", "restart_page", "restart_class"):
    for k in ("lo", "hi", "p"):
        xs = [r[name][k] for r in rows]
        res["summary"][f"{name}.{k}"] = dict(mean=statistics.mean(xs), sd=statistics.stdev(xs))
json.dump(res, open(os.path.join(out, f"seeds_{rd}.json"), "w"), indent=1, sort_keys=True)
print(rd, "done")
