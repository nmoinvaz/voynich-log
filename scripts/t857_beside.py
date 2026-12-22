"""T857: language A/B beside rows and restricted-set sizes. Usage: t857_beside.py IVTFF_DIR OUT"""
import sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
import t857_recount as R
d, out = sys.argv[1:3]
rows = []
for rd in ("ZL3b", "IT2a"):
    s = R.stats(R.paragraphs(f"{d}/{rd}-n.txt", "V4V7"), "V4V7")
    for L in ("A", "B"):
        items = [i for i in s["items"] if str(i[0][1]) == L]
        g = {}
        for k, x, y, *_ in items: g.setdefault(k, []).append((x, y))
        kept = {k: v for k, v in g.items() if len(v) >= 8}
        rows.append((rd, "lang" + L, len(items), round(R.combine([([a for a, _ in v], [b for _, b in v]) for v in kept.values()]), 4)))
    none = sum(1 for i in s["items"] if i[0][1] not in ("A", "B"))
    rows.append((rd, "lang-other-paragraphs", none, ""))
    rows.append((rd, "restricted n before / after stratum filter", f"{s['n_R_pre']}/{s['n_R']}", ""))
with open(f"{out}/beside_recount.csv", "w") as fh:
    fh.write("reading,set,n,rho\n"); [fh.write(",".join(map(str, r)) + "\n") for r in rows]
print(open(f"{out}/beside_recount.csv").read())
