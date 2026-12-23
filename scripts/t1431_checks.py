"""T1431: build checks.csv from checks_raw.csv and counts.csv (adds deciding flag, target and failing-case locations)."""
import csv, sys, os
d = sys.argv[1]
raw = list(csv.DictReader(open(os.path.join(d, "run1/checks_raw.csv"))))
cnt = list(csv.DictReader(open(os.path.join(d, "run1/counts.csv"))))
cline = {(c["reading"], c["lang"]): i + 2 for i, c in enumerate(cnt)}
tline = {"A": 3, "B": 4}
DEC = {"lines", "across_pairs", "last_info", "kept_independent_draws"}
rows = []
for r in raw:
    dec = r["reading"] == "logged" and r["measure"] in DEC
    ok = r["match"] == "True"
    loc = "" if ok else "results/t1431/run1/counts.csv:%d vs results/t106.md:%d" % (cline[(r["reading"], r["lang"])], tline[r["lang"]])
    rows.append([r["reading"], r["lang"], r["measure"], r["target"], r["own"], "yes" if dec else "no", "match" if ok else "differs", r["tolerance"], "results/t106.md:%d" % tline[r["lang"]], loc])
for L in "AB":
    la = float([c for c in cnt if c["reading"] == "logged" and c["lang"] == L][0]["last"])
    kp = float([c for c in cnt if c["reading"] == "logged" and c["lang"] == L][0]["kept_draws_mean"])
    ok = la >= 0.021 and kp <= 0.5
    rows.append(["logged", L, "call: last info >= 2.1% and kept <= 50%", "true", "%.4f, %.3f" % (la, kp), "yes", "match" if ok else "differs", "T106 rule, Voynich side", "tasks.csv:107", ""])
with open(os.path.join(d, "checks.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow("reading,lang,measure,target,own,deciding,result,tolerance,target_at,failing_case_at".split(","))
    w.writerows(rows)
print(open(os.path.join(d, "checks.csv")).read())
