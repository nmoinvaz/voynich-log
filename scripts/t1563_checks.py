"""Compare every number of results/t291.md and F292 with the recount. Usage: t1563_checks.py RECOUNT.json OUT.csv"""
import csv, json, math, statistics, sys

d = json.load(open(sys.argv[1]))
MD, F = "results/t291.md", "findings.csv:293"


def tolerance(block, key, scale=1.0, half=0.005):
    """Plan tolerance for a generated value: seed spread (and bootstrap draws for interval ends), SE_target = SE_own."""
    seeds = list(block["seeds"].values())
    values = [s[key] for s in seeds]
    se = statistics.stdev(values) * (math.sqrt(3) if key in ("later", "groups") else 1 / math.sqrt(3))
    if key in ("lo", "hi"):
        se = math.hypot(se, block["pooled"]["se_" + key])
    return 4 * math.sqrt(2) * se * scale + half


rows = []


def check(name, target, own, tol, source, fmt="{:+.2f}"):
    shown = fmt.format(own)
    ok = abs(float(shown) - target) <= tol + 1e-9 if tol else float(shown) == target
    rows.append([name, fmt.format(target), shown, f"{tol:.4f}" if tol else "exact", source, "yes", "pass" if ok else "fail"])


def interval_tol(x, key):
    return 4 * math.sqrt(2) * x["se_" + key] + 0.005


TABLE = {"A+B": (5, 17, -0.06, -0.59, 0.52, 7, 0.075), "A": (6, 10, -0.28, -1.02, 0.49, 4, 0.013),
         "B": (7, 7, 0.25, -0.47, 1.12, 3, 0.164)}
for name, (line, n, diff, lo, hi, later, slope) in TABLE.items():
    x, src, label = d["voynich"][name], f"{MD}:{line}", f"Voynich {name}"
    check(f"{label} groups", n, x["groups"], 0, src, "{:.0f}")
    check(f"{label} difference", diff, x["diff"], 0, src)
    check(f"{label} CI low", lo, x["lo"], interval_tol(x, "lo"), src)
    check(f"{label} CI high", hi, x["hi"], interval_tol(x, "hi"), src)
    check(f"{label} later > first", later, x["later"], 0, src, "{:.0f}")
    check(f"{label} groups in later > first", n, x["groups"], 0, src, "{:.0f}")
    check(f"{label} slope", slope, x["slope"], 0, src, "{:+.3f}")

CONTROL = {"RESET": (8, 24, 1.13, -0.08, 2.55, 15, 0.436), "CONTINUOUS": (9, 24, -1.70, -4.74, 0.81, 12, -0.241)}
for name, (line, n, diff, lo, hi, later, slope) in CONTROL.items():
    block, src = d[name], f"{MD}:{line}"
    x = block["pooled"]
    check(f"{name} groups", n, x["groups"], 0, src, "{:.0f}")
    check(f"{name} difference", diff, x["diff"], tolerance(block, "diff"), src)
    check(f"{name} CI low", lo, x["lo"], tolerance(block, "lo"), src)
    check(f"{name} CI high", hi, x["hi"], tolerance(block, "hi"), src)
    check(f"{name} later > first", later, x["later"], tolerance(block, "later", half=0.5), src, "{:.0f}")
    check(f"{name} groups in later > first", n, x["groups"], 0, src, "{:.0f}")
    check(f"{name} slope", slope, x["slope"], tolerance(block, "slope", half=0.0005), src, "{:+.3f}")

R, C, AB = d["RESET"], d["CONTINUOUS"], d["voynich"]["A+B"]
check("gate line RESET CI low", -0.08, R["pooled"]["lo"], tolerance(R, "lo"), f"{MD}:11")
check("gate line CONTINUOUS CI low", -4.74, C["pooled"]["lo"], tolerance(C, "lo"), f"{MD}:11")
check("gate line CONTINUOUS CI high", 0.81, C["pooled"]["hi"], tolerance(C, "hi"), f"{MD}:11")
check("quire starts in the B layout", 10, d["quire_starts"], 0, f"{MD}:11", "{:.0f}")
check("call line A+B difference", -0.06, AB["diff"], 0, f"{MD}:12")
check("call line A+B CI low", -0.59, AB["lo"], interval_tol(AB, "lo"), f"{MD}:12")
check("call line A+B CI high", 0.52, AB["hi"], interval_tol(AB, "hi"), f"{MD}:12")

check("F292 RESET difference", 1.13, R["pooled"]["diff"], tolerance(R, "diff"), F)
check("F292 RESET CI low", -0.08, R["pooled"]["lo"], tolerance(R, "lo"), F)
check("F292 RESET CI high", 2.55, R["pooled"]["hi"], tolerance(R, "hi"), F)
check("F292 RESET slope", 0.44, R["pooled"]["slope"], tolerance(R, "slope"), F)
check("F292 quire groups per run (seed)", 8, max(s["groups"] for s in R["seeds"].values()), 0, F, "{:.0f}")
check("F292 A+B difference", -0.06, AB["diff"], 0, F)
check("F292 A+B CI low", -0.59, AB["lo"], interval_tol(AB, "lo"), F)
check("F292 A+B CI high", 0.52, AB["hi"], interval_tol(AB, "hi"), F)
check("F292 A+B slope", 0.075, AB["slope"], 0, F, "{:+.3f}")
check("F292 A difference", -0.28, d["voynich"]["A"]["diff"], 0, F)
check("F292 B difference", 0.25, d["voynich"]["B"]["diff"], 0, F)
check("F292 later > first", 7, AB["later"], 0, F, "{:.0f}")
check("F292 groups", 17, AB["groups"], 0, F, "{:.0f}")
check("F292 CONTINUOUS difference", -1.70, C["pooled"]["diff"], tolerance(C, "diff"), F)
check("F292 CONTINUOUS CI low", -4.74, C["pooled"]["lo"], tolerance(C, "lo"), F)
check("F292 CONTINUOUS CI high", 0.81, C["pooled"]["hi"], tolerance(C, "hi"), F)

gates = [("gate RESET CI above 0", "FAIL", "PASS" if R["pooled"]["lo"] > 0 else "FAIL"),
         ("gate CONTINUOUS includes 0", "PASS", "PASS" if C["pooled"]["lo"] <= 0 <= C["pooled"]["hi"] else "FAIL")]
call = "control-failed" if gates[0][2] == "FAIL" or gates[1][2] == "FAIL" else "scored"
for name, target, own in gates + [("call", "control-failed", call)]:
    rows.append([name, target, own, "exact", F, "yes", "pass" if target == own else "fail"])

with open(sys.argv[2], "w", newline="") as out:
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["name", "T291", "recount", "tolerance", "source", "deciding", "pass"])
    w.writerows(rows)
print(len(rows), "rows,", sum(r[-1] == "fail" for r in rows), "fail")
for r in rows:
    if r[-1] == "fail" or float(r[2].replace("FAIL", "0").replace("PASS", "0").replace("control-failed", "0")) != float(r[1].replace("FAIL", "0").replace("PASS", "0").replace("control-failed", "0")):
        print("differs:", r)
