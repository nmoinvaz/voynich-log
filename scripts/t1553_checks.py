"""T1553: compare every value in results/t285.md and F287 with the recount, under the tolerances in plan.md.
Usage: t1553_checks.py COUNTS.json CHECKS.csv"""
import csv, json, math, sys
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parent.parent
C = json.loads(Path(sys.argv[1]).read_text())
SEPS = ("24", "48", "96", "192", "384", "768", "1536", "3072", "6144")
MEDIANS = ("median glyph", "median start", "median end", "median word")
TEST = ("0.9 12", "0.9 13", "0.9 14")
rows = []

def add(name, theirs, ours, tol, ok, deciding, where):
    rows.append([name, theirs, ours, tol, "yes" if ok else "NO", "yes" if deciding else "no", where])

def near(name, theirs, ours, tol, deciding, where, digits=2):
    add(name, f"{theirs:.{digits}f}", f"{ours:.{digits + 1}f}", f"{tol:.3f}", abs(theirs - ours) <= tol, deciding, where)

def values(r):
    d = {"page style": r["style"], "share > 2": r["share"], **dict(zip(MEDIANS, r["gm"])), **{f"D({s})": r["cv"][s] for s in SEPS}, "rise": r["rise"]}
    return d

HALF = {"share > 2": .005, **{m: .05 for m in MEDIANS}}
DIGITS = {m: 1 for m in MEDIANS}

report = (ROOT / "results/t285.md").read_text().splitlines()
T, lines, misses, listed, counts = {}, {}, [], set(), None
for n, line in enumerate(report, 1):
    where = f"results/t285.md:{n}"
    cell = [c.strip() for c in line.split("|")[1:-1]]
    if len(cell) == 14 and cell[0].startswith(("Voynich", "fit", "test")):
        name = cell[0]
        key = ("voynich" if name == "Voynich B (ZL, S79 loader)" else "shuffled" if name.startswith("Voynich B, page") else
               f"{name.split()[-1]} {name.split()[2].rstrip(',')}")
        nums = [float(cell[1]), float(cell[2].rstrip("%")) / 100] + [float(x) for x in cell[3].split("/")] + [float(x) for x in cell[4:14]]
        T[key] = dict(zip(["page style", "share > 2", *MEDIANS, *(f"D({s})" for s in SEPS), "rise"], nums))
        lines[key] = where
    if line.startswith("- Test seeds:"):
        misses = [int(x) for x in line.split("S79 misses ")[1].split(" (")[0].split(",")]
        listed = set(line.split("(")[-1].rstrip(")").split(", "))
        counts = [int(line.split("within 0.10: ")[k].split("/")[0]) for k in (1, 2)]
        test_line = where
    if line.startswith("- Control:"):
        control_line, control, vstar = where, line.split()[2].rstrip(";"), float(line.split("v* = ")[1].split()[0])
    if line.startswith("- Verdict:"):
        verdict_line, call = where, line.split(": ", 1)[1]
assert len(T) == 11 and len(misses) == 3

V = C["voynich"]
for key, deciding in (("voynich", ("page style", "D(384)", "D(6144)", "rise")), ("shuffled", ("rise",))):
    for m, ours in values(C[key]).items():
        d = DIGITS.get(m, 2)
        a, b = (f"{T[key][m]:.0%}", f"{ours:.0%}") if m == "share > 2" else (f"{T[key][m]:.{d}f}", f"{ours:.{d}f}")
        add(f"{key} {m}", a, b, "exact", a == b, m in deciding, lines[key])

ok_control = V["rise"] >= .15 and abs(C["shuffled"]["rise"]) < .07
add("control", control, "PASS" if ok_control else "FAIL", "exact", control == ("PASS" if ok_control else "FAIL"), True, control_line)
add("v*", vstar, C["v_star"], "exact", vstar == C["v_star"], True, control_line)

for v in (.3, .5, .7, .8, .9, .95):
    key = f"{v} 11"
    spread = {m: stdev(values(C["runs"][f"{v} {s}"])[m] for s in range(11, 19)) for m in values(V)}
    for m, ours in values(C["runs"][key]).items():
        near(f"v {v} seed 11 {m}", T[key][m], ours, 4 * math.sqrt(2) * spread[m] + HALF.get(m, .005), m in ("page style", "rise"), lines[key], DIGITS.get(m, 2))

tol = {}
for m in values(V):
    theirs, ours = [T[k][m] for k in TEST], [values(C["runs"][k])[m] for k in TEST]
    tol[m] = 4 * math.hypot(stdev(theirs), stdev(ours)) + HALF.get(m, .005)
    for k, a, b in zip(TEST, theirs, ours):
        near(f"test seed {k.split()[1]} {m}", a, b, tol[m], m in ("page style", "rise"), lines[k], DIGITS.get(m, 2))
    near(f"test mean {m}", mean(theirs), mean(ours), 4 * math.hypot(stdev(theirs), stdev(ours)) / math.sqrt(3) + HALF.get(m, .005), False, lines[TEST[0]])

found = [list(F) for F in (C["runs"][k]["misses"] for k in TEST)]
per = [len(f) for f in found]
miss_tol = 4 * math.hypot(stdev(misses), stdev(per)) + .5
for k, a, b in zip(TEST, misses, per):
    near(f"test seed {k.split()[1]} S79 misses", a, b, miss_tol, True, test_line, 0)
union = set().union(*found)
add("S79 measures missed in any test seed", " ".join(sorted(listed)), " ".join(sorted(union)), "same set", listed == union, False, test_line)

with open(ROOT / "findings.csv", newline="") as f:
    reader = csv.reader(f)
    f287 = next(f"findings.csv:{reader.line_num}" for r in reader if r[0] == "F287")
for label, m, lo, hi in (("D(6144)", "D(6144)", 1.67, 1.80), ("D(384)", "D(384)", 1.31, 1.34), ("rise", "rise", .34, .46), ("page style", "page style", 5.47, 6.83)):
    ours = [values(C["runs"][k])[m] for k in TEST]
    near(f"F287 range {label} low", lo, min(ours), tol[m], True, f287)
    near(f"F287 range {label} high", hi, max(ours), tol[m], True, f287)
near("F287 range misses low", 9, min(per), miss_tol, True, f287, 0)
near("F287 range misses high", 11, max(per), miss_tol, True, f287, 0)

rise_hits = sum(abs(C["runs"][k]["rise"] - V["rise"]) <= .10 for k in TEST)
curve_hits = sum(all(abs(C["runs"][k]["cv"][s] - V["cv"][s]) <= .10 for s in ("24", "384", "6144")) for k in TEST)
for label, a, b in (("rise", counts[0], rise_hits), ("curve", counts[1], curve_hits)):
    p = (a + b + 1) / 8
    t = 4 * math.sqrt(2 * p * (1 - p) / 3) + 1 / 6
    add(f"test seeds with {label} within 0.10", f"{a}/3", f"{b}/3", f"{t:.3f} (share)", abs(a - b) / 3 <= t, True, test_line)
ours_call = "supported" if rise_hits >= 2 and curve_hits >= 2 else "not supported"
add("final call", call, ours_call, "exact", call == ours_call, True, verdict_line)

for name, printed, key, m in (
        [(f"F287 sweep style v {v}", p, f"{v} 11", "page style") for v, p in zip((.3, .5, .7, .8, .9, .95), (2.9, 3.1, 4.1, 4.5, 5.9, 8.0))] +
        [(f"F287 sweep rise v {v}", p, f"{v} 11", "rise") for v, p in zip((.3, .5, .7, .8, .9, .95), (.02, .08, .16, .22, .39, .73))] +
        [("F287 style range low", 5.5, TEST[2], "page style"), ("F287 style range high", 6.8, TEST[1], "page style")]):
    h = .05 if m == "page style" else .005
    add(name + " rounds the report", printed, T[key][m], f"{h} (text)", abs(printed - T[key][m]) <= h + 1e-9, True, f287)

for k in TEST:
    seed = k.split()[1]
    for label, ok, ours in (("D(384) below Voynich", C["runs"][k]["cv"]["384"] < V["cv"]["384"], C["runs"][k]["cv"]["384"] - V["cv"]["384"]),
                            ("rise above Voynich", C["runs"][k]["rise"] > V["rise"], C["runs"][k]["rise"] - V["rise"])):
        add(f"F287 direction, seed {seed} {label}", "yes", f"{ours:+.3f}", "sign", ok, False, f287)

show = lambda m, x: f"{x:.0%}" if m == "share > 2" else f"{x:.{DIGITS.get(m, 2)}f}"
cells = [(k, m) for k in T for m in T[k]]
same = sum(show(m, T[k][m]) == show(m, values(C[k] if k in C else C["runs"][k])[m]) for k, m in cells)
add("table cells identical at the printed digits", len(cells), same, "exact", same == len(cells), False, "results/t285.md:5")

with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "T285", "recount", "tolerance", "pass", "deciding", "where"])
    w.writerows(rows)
bad = [r for r in rows if r[4] == "NO"]
print(f"{len(rows)} rows, {sum(r[5] == 'yes' for r in rows)} deciding, {len(bad)} failing ({sum(r[5] == 'yes' for r in bad)} deciding)")
for r in bad:
    print("FAIL", r)
print("rise hits", rise_hits, "curve hits", curve_hits, "v*", C["v_star"], "control", ok_control)
