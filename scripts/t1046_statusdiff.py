"""T1046: every ID whose status differs from T832's excluded.csv or distances.csv, as file:line.
Usage: t1046_statusdiff.py T832_DIR PAIRS_CSV OUT_CSV"""
import csv, sys

d832, pairs, out = sys.argv[1:4]
name = {"IT": "IT2a", "GC": "GC2a"}
files = {"IT2a": "IT2a-n.txt", "GC2a": "GC2a-n.txt"}
ref = {}
for r in csv.DictReader(open(f"{d832}/excluded.csv")):
    ref[r["reading"], f"{r['page']}.{r['number']}"] = r["reason"]
for r in csv.DictReader(open(f"{d832}/distances.csv")):
    ref[r["reading"], f"{r['page']}.{r['number']}"] = "eligible"
rows = []
seen = set()
for r in csv.DictReader(open(pairs)):
    k = name[r["reading"]], r["id"]
    seen.add(k)
    if ref.get(k) != r["status"]:
        rows.append([k[0], k[1], ref.get(k, "absent"), r["status"], f"ZL3b-n.txt:{r['zl_line']}",
                     f"{files[k[0]]}:{r['other_line']}" if r["other_line"] else "", r["zl_units"], r["other_units"]])
for k, v in ref.items():
    if k not in seen:
        rows.append([k[0], k[1], v, "absent", "", "", "", ""])
with open(out, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["reading", "id", "T832_status", "recount_status", "ZL_file_line", "other_file_line", "ZL_units", "other_units"])
    w.writerows(rows)
print(out, len(rows))
