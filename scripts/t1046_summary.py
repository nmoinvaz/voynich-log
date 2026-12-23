"""T1046: tabulate each variant run. Usage: t1046_summary.py RUN_DIR OUT_CSV"""
import csv, os, sys

run, out = sys.argv[1:3]
rows = []
for tag in sorted(os.listdir(run)):
    d = os.path.join(run, tag)
    if not os.path.isdir(d):
        continue
    c = {r["check"]: r for r in csv.DictReader(open(f"{d}/checks.csv"))}
    cmp = {r["check"]: r for r in csv.DictReader(open(f"{d}/compare.csv"))}
    diff = [r for k, r in cmp.items() if k.startswith("rows with a different")][0]["observed"]
    fails = sum(1 for r in c.values() if r["result"] == "FAIL")
    g = lambda s: c[s]["observed"]
    rows.append([tag, g("IT missing"), g("IT short"), g("IT eligible"), g("IT own number is the unique nearest line"),
                 g("GC missing"), g("GC short"), g("GC eligible"), g("GC own number is the unique nearest line"),
                 int(g("IT flags")) + int(g("GC flags")), int(g("IT reciprocal swaps")) + int(g("GC reciprocal swaps")),
                 fails, diff])
with open(out, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["variant", "IT_missing", "IT_short", "IT_eligible", "IT_matched", "GC_missing", "GC_short",
                "GC_eligible", "GC_matched", "flags", "swaps", "failed_checks", "distance_rows_differing_from_T832"])
    w.writerows(rows)
print(open(out).read())
