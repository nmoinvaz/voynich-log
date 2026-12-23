"""T1199. Every number in results/t901/README.md and row F1015, against the replayed JSON files.

Usage: t1199_compare.py  (from anywhere; prints a markdown table and exits 1 on a mismatch)
"""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
R = root / "results/t1199/replay"
g, s = (json.loads((R / f"{n}.json").read_text()) for n in ("gate", "score"))
before = json.loads((root / "results/t881/gate.json").read_text())
rows, bad = [], 0


def near(label, logged, value, scale=1):
    """logged is the text's own digits; it matches if value rounds to it at that precision."""
    global bad
    digits = len(logged.split(".")[1].rstrip("%")) if "." in logged else 0
    shown = f"{value * scale:.{digits}f}"
    want = f"{float(logged.rstrip('%')):.{digits}f}"
    ok = float(shown) == float(want)
    bad += not ok
    rows.append((label, logged, f"{value * scale:.{digits + 2}f}", "yes" if ok else "NO"))


def excess(r):
    return r["S"] - r["S_null"]


Z, I = (s["readings"][n] for n in ("ZL", "IT"))
both = lambda label, z, i, f: (near(f"{label}, ZL", z, f(Z)), near(f"{label}, IT2a", i, f(I)))
adj = lambda r: r["adjacent"]["edges"]["all"]
both("pairs touching twice or more (README, F1015)", "1887", "1789", lambda r: adj(r)["pairs"])
both("adjacencies", "6091", "5705", lambda r: adj(r)["adjacencies"])
both("S (README, F1015)", ".042", ".037", lambda r: adj(r)["S"])
both("S over exchanged copies (README, F1015)", ".026", ".022", lambda r: adj(r)["S_null"])
both("S minus that (README, F1015)", ".016", ".015", lambda r: excess(adj(r)))
both("adjacent p (README, F1015)", ".001", ".012", lambda r: adj(r)["p"])
both("placebo p (README, F1015)", ".75", ".31", lambda r: r["placebo"]["edges"]["all"]["p"])
near("IT2a copies at or above the real value (of 999)", "11", adj(I)["p"] * 1000 - 1)
near("copies allowed by p <= .01", "9", .01 * 1000 - 1)


def kept(r, text=None):
    r = (r[text] if text else r)["adjacent"]
    return excess(r["edges"]["all"]) / excess(r["one_glyph"]["all"])


for label, z, i, text in (("manuscript", "38", "41", None), ("Latin", "107", "111", "Latin"),
                          ("Naibbe", "98", "100", "Naibbe")):
    for name, logged, r in (("ZL", z, Z), ("IT2a", i, I)):
        near(f"share of T881's excess kept (%), {label}, {name}", logged, kept(r, text), 100)
for name, key, word, edge in (("ZL", "ZL", "97", "-1"), ("IT2a", "IT", "99", "8")):
    near(f"share kept (%), planted 70/30, {name}", word,
         g[key]["word"]["edges"]["S_minus_null"] / before[key]["planted_70_30"]["adj"]["S_minus_null"], 100)
    near(f"share kept (%), planted edge-only, {name}", edge,
         g[key]["edge"]["edges"]["S_minus_null"] / g[key]["edge"]["one_glyph"]["S_minus_null"], 100)
near("F1015 'about 40%' remains, mean of ZL and IT2a (%)", "40", (kept(Z) + kept(I)) / 2, 100)

for arm, key, z, i in (("shuffled", "edges", "0", "0"), ("word", "edges", "36", "38"),
                       ("common", "edges", "38", "37"), ("edge", "edges", "0", "2"),
                       ("edge", "one_glyph", "40", "40")):
    for name, k, logged in (("ZL", "ZL", z), ("IT2a", "IT", i)):
        near(f"gate found of 40, {arm} {key}, {name}", logged, g[k][arm][key]["found"])

for text, z, zp, i, ip in (("Latin", ".001", ".073", ".001", ".71"), ("Naibbe", ".001", ".43", ".001", ".77")):
    for name, r, a, p in (("ZL", Z, z, zp), ("IT2a", I, i, ip)):
        near(f"fixture {text} adjacent p, {name}", a, r[text]["adjacent"]["edges"]["all"]["p"])
        near(f"fixture {text} placebo p, {name}", p, r[text]["placebo"]["edges"]["all"]["p"])

for label, part, z, zp, i, ip in (
        ("Currier A", "A", ".016", ".14", ".031", ".082"), ("Currier B", "B", ".017", ".006", ".014", ".025"),
        ("one edit apart", "one_edit", ".029", ".035", ".011", ".15"),
        ("other than one edit", "rest", ".014", ".007", ".016", ".017"),
        ("both among 50 commonest", "common", ".014", ".013", ".013", ".029"),
        ("other than 50 commonest", "other", ".026", ".032", ".024", ".066")):
    for name, r, d, p in (("ZL", Z, z, zp), ("IT2a", I, i, ip)):
        near(f"{label}, S minus copies, {name}", d, excess(r["adjacent"]["edges"][part]))
        near(f"{label}, p, {name}", p, r["adjacent"]["edges"][part]["p"])

ok = s["verdict"] == "undecided" and g["passed"]
bad += not ok
rows.append(("verdict; gate", "undecided; passed", f"{s['verdict']}; {'passed' if g['passed'] else 'failed'}",
             "yes" if ok else "NO"))
print("| Number | Logged | Replayed | Match |\n|---|---:|---:|---|")
print("\n".join("| " + " | ".join(r) + " |" for r in rows))
print(f"{len(rows)} compared, {bad} differ", file=sys.stderr)
sys.exit(bad > 0)
