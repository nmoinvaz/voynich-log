"""T858. Compare the recount with T842's score.json and gate.json. Usage: t858_compare.py T842DIR T858DIR"""
import csv, json, sys
from math import sqrt
from pathlib import Path

a, b = Path(sys.argv[1]), Path(sys.argv[2])
score, gate = json.loads((a / "score.json").read_text()), json.loads((a / "gate.json").read_text())
mine, flt = json.loads((b / "recount_base.json").read_text()), json.loads((b / "filter.json").read_text())
rows = []


def add(cid, name, reading, got, want, tol=0.0, note=""):
    ok = abs(got - want) <= tol
    rows.append([cid, name, reading, got if isinstance(got, int) else round(got, 4),
                 want if isinstance(want, int) else round(want, 4), "pass" if ok else "FAIL", note])


for r in ("ZL", "IT"):
    m, s, g = mine[r], score["main"][r], gate[r]
    add("C0", "sha256 matches", r, int(m["digest"] == score["input"][r]["sha256"]), 1)
    add("C1", "B words", r, m["words"], g["words"])
    add("C2", "once-only words", r, m["once"], g["once"])
    add("C3", "movable once-only words", r, m["movable"], g["once that can move"])
    add("C4", "once-only words not splitting into two 5+ types", r, m["unsplit"], g["once unsplit"],
        note=f"split subset {m['split']} of {m['once']} ({m['split'] / m['once']:.1%})")
    add("C5", "X", r, m["X"], s["X"])
    add("C6", "Xu", r, m["Xu"], s["Xu"])
    add("C7", "X1", r, m["X1"], s["X1"])
    se = s["SD"] / sqrt(999)
    add("C8", "exact E under within-cell exchange vs 999-shuffle E (tol 3 SE)", r, m["E_exact"], s["E"], 3 * se,
        f"diff {m['E_exact'] - s['E']:+.2f} = {(m['E_exact'] - s['E']) / se:+.1f} SE")
    add("C8", "exact Eu vs shuffle Eu (tol 3 SE)", r, m["Eu_exact"], s["Eu"], 3 * s["SD"] / sqrt(999) * sqrt(s["Eu"] / s["E"]),
        "SE of Xu approximated from X's SD scaled")
    add("C8", "exact E1 vs shuffle E1 (tol .3)", r, m["E1_exact"], s["E1"], .3, "one-edit pairs, sd about 1.9")
    arm = g["arms"]["nothing"]
    add("C8b", "exact E vs mean of E over 200 unplanted gate copies (tol 3 SE)", r, m["E_exact"], arm["E"],
        3 * arm["SD"] / sqrt(999 * 200 / 1.0) * 1.0, "SE of an arm mean taken as SD/sqrt(999*200)")
    add("C9", "R from exact E within .003 of score R", r, m["R_exact"], s["R"], .003)
    add("C10", "edge sets by hash and by DP agree (once-only pairs at one edit)", r, int(m["edges_agree"]), 1,
        note=f"{m['edges_dp']} pairs")
    add("C10", "retyped T842 near() vs edit distance, all once-only pairs", r, flt[r]["disagreements"], 0,
        note=f"{flt[r]['pairs tested (length diff <= 1)']} pairs")
rule = all(mine[r]["R_exact"] < .03 for r in mine)
add("C12", "verdict refuted from recounted R (<+3% in both)", "both", int(rule), int(score["verdict"] == "refuted"),
    note="placebo not recomputed; score.json says quiet")
with open(b / "checks.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["check", "what", "reading", "recount", "T842", "result", "note"])
    w.writerows(rows)
    w.writerow(["C11", "cell counts: ZL cells %d (%d with once-only), IT cells %d (%d)" % (
        mine["ZL"]["cells"], mine["ZL"]["cells with once-only"], mine["IT"]["cells"], mine["IT"]["cells with once-only"]),
        "both", "", "", "info", "no T842 output lists cell counts; tested through C8, C8b"])
for r in rows:
    print(*r, sep=" | ")
print("FAILS:", sum(r[5] == "FAIL" for r in rows))
