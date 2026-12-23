import csv, math, sys, os
D = sys.argv[1]
T = {"A": dict(n=207, obs=.285, mean=.234, ratio=1.22, p=.032), "B": dict(n=285, obs=.267, mean=.282, ratio=0.95, p=.801)}
LOC = {"units": "scripts/t138_141.py:19", "match": "scripts/t138_141.py:46", "derived": "scripts/t138_141.py:46; scripts/t130_133.py:20"}
rows = []
raw = list(csv.DictReader(open(os.path.join(D, "checks_raw.csv"))))
for r in raw:
    dec = "deciding" if r["variant"] == "deleted" else "diagnostic"
    where = "" if r["result"] == "pass" else ("scripts/t130_133.py:19" if r["variant"] == "committed" else "")
    rows.append([f"reviewed convention, loader {r['variant']}", dec, r["lang"], r["row"], r["target"], r["mine"], r["tolerance"], r["result"], where])
bp = {(r["variant"], r["rule"], r["lang"]): r for r in csv.DictReader(open(os.path.join(D, "first_pass.csv")))}
for L in "AB":
    r = bp[("committed", "first", L)]; t = T[L]
    n, obs, mean, ratio, p = int(r["n"]), float(r["obs"]), float(r["mean"]), float(r["ratio"]), float(r["p"])
    se = float(r["se"])
    tests = [("units", t["n"], n, 0, n == t["n"], "scripts/t138_141.py:19; scripts/t130_133.py:17-20"),
             ("match share %", t["obs"] * 100, obs * 100, .05, round(obs, 3) == t["obs"], "scripts/t138_141.py:46; scripts/t130_133.py:20"),
             ("re-paired %", t["mean"] * 100, mean * 100, 4 * math.sqrt(2) * se * 100 + .05, abs(t["mean"] - mean) * 100 <= 4 * math.sqrt(2) * se * 100 + .05, "scripts/t138_141.py:46; scripts/t130_133.py:20"),
             ("ratio", t["ratio"], ratio, 4 * ratio * math.sqrt(2) * se / mean + .005, abs(t["ratio"] - ratio) <= 4 * ratio * math.sqrt(2) * se / mean + .005, "scripts/t138_141.py:46; scripts/t130_133.py:20"),
             ("p", t["p"], p, 4 * math.sqrt(p * (1 - p) / 1000 + t["p"] * (1 - t["p"]) / 1000) + .0005, abs(t["p"] - p) <= 4 * math.sqrt(p * (1 - p) / 1000 + t["p"] * (1 - t["p"]) / 1000) + .0005, "scripts/t138_141.py:46; scripts/t130_133.py:20")]
    for name, tg, mi, tol, ok, loc in tests:
        rows.append(["blind pass (plan.md parse)", "diagnostic", L, name, f"{tg:.6g}", f"{mi:.6g}", f"{tol:.6g}", "pass" if ok else "FAIL", "" if ok else loc])
# call
d = {(r["variant"], r["lang"]): r for r in raw}
cl = {}
for r in raw:
    if r["variant"] == "deleted" and r["row"] in ("ratio", "p"):
        cl[(r["lang"], r["row"])] = float(r["mine"])
a_ok = not (cl[("A", "ratio")] >= 1.3 and cl[("A", "p")] < .01) and not (cl[("B", "ratio")] >= 1.3 and cl[("B", "p")] < .01)
ref = not (cl[("A", "ratio")] < 1.1 and cl[("B", "ratio")] < 1.1)
rows.append(["call: not finalis-like, not refuted (undecided)", "deciding", "A,B", "call", "undecided", "undecided" if a_ok and ref else "other", "", "pass" if a_ok and ref else "FAIL", ""])
with open(os.path.join(D, "checks.csv"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["reading", "role", "lang", "row", "target", "mine", "tolerance", "result", "failing_at"])
    w.writerows(rows)
print(sum(1 for r in rows if r[1] == "deciding"), "deciding;", sum(1 for r in rows if r[1] == "deciding" and r[7] != "pass"), "failing")
