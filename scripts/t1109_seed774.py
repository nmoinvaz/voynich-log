"""T1109 exploratory: bootstrap intervals under Random(774) and rng.choices, ZL3b pass 2 units.

usage: t1109_seed774.py RESULTS_DIR
"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1109_recount as R

res = sys.argv[1]
R.PCT = "rank"
us = []
for ln in list(open(os.path.join(res, "pass2", "units_ZL3b.tsv")))[1:]:
    pg, lid, up, lo, lang = ln.rstrip("\n").split("\t")
    us.append((int(pg), up, lo, lang, lid))
pub = {"all": (0.8640080560191703, 1.1212122938445324), "A": (0.8888888888888888, 1.2380952380952381),
       "B": (0.8152771120876079, 1.1403061876485572)}
out = ["subset,published_low,published_high,recount_low,recount_high,note"]
for lab, sub in (("all", us), ("A", [u for u in us if u[3] == "A"]), ("B", [u for u in us if u[3] == "B"])):
    pp = R.exact(sub)[5]
    pages = sorted(pp)
    rng = random.Random(774)
    rs = []
    for _ in range(2000):
        pick = rng.choices(pages, k=len(pages))
        rs.append(sum(pp[p][0] for p in pick) / sum(pp[p][1] for p in pick))
    lo, hi = R.central(rs)
    out.append("%s,%.4f,%.4f,%.4f,%.4f,exploratory; Random(774) with rng.choices; rank ends" % (lab, *pub[lab], lo, hi))
open(os.path.join(res, "seed774.csv"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
