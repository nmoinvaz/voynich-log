#!/usr/bin/env python3
"""Compare T743's printed numbers with the recount and write checks.csv (T1293)."""
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T743 = ROOT / "results/t743"
rows = []


def add(name, theirs, mine, tolerance, deciding, passed):
    rows.append([name, theirs, mine, tolerance, "yes" if deciding else "no",
                 "pass" if passed else "FAIL"])


def spread(k, trials=200):
    p = (k + .5) / (trials + 1)
    return 3 * math.sqrt(trials * p * (1 - p))


def table(path, width):
    for number, line in enumerate(path.read_text().splitlines(), 1):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == width and cells[0][:1] == "F" and cells[0][1:2].isdigit():
            yield number, cells


def main():
    mine = {(r["finding"], r["reading"], r["unit"]): r
            for r in json.loads((ROOT / "results/t1293" / sys.argv[1]).read_text())}
    pairs = {(c[0], c[2], c[3]): int(c[5]) for _, c in table(T743 / "units.md", 13)}
    published = {tuple(c[:3]): c for _, c in table(T743 / "t743.md", 13)}
    null_units = [k for k, c in published.items() if c[11] == "null"]
    hand1 = [k for k in published if k[0] == "F800" and k[2].startswith("1 / ")]
    add("by-unit table rows", len(published), len(mine), "exact", True, set(published) == set(mine))
    add("logged null units", 18, len(null_units), "exact", True, len(null_units) == 18)

    for key, c in published.items():
        name = " ".join(key)
        _, _, _, e, level, _, fixed, binomial, predicted, cut, completed, side, call = c
        r = mine.get(key)
        if r is None:
            add(f"{name}: unit", "listed", "not built", "exact", key in null_units, False)
            continue
        null = key in null_units
        deciding = null or key in hand1 or key[0] == "F800" and key[2] == "2 / M"
        add(f"{name}: pairs", pairs[key], r["n"], "exact", deciding, pairs[key] == r["n"])
        add(f"{name}: E", e, f"{r['E']:.2f}", "exact at 2 decimals", deciding, f"{r['E']:.2f}" == e)
        if side != "not read":
            got = "excess" if r["p"] < r["level"] else "null"
            add(f"{name}: side", side, f"{got} (O {r['observed']}, p {r['p']:.4f})", "same side",
                null, got == side)
        add(f"{name}: cut", cut, r["cut"], f"{r['cut_low']}..{r['cut_high']}", False,
            r["cut_low"] <= int(cut) <= r["cut_high"])
        if fixed != "-":
            k = int(fixed.split("/")[0])
            tol = spread(r["fixed"], 20)
            add(f"{name}: fixed detections of 20", k, r["fixed"], f"{tol:.1f}", False,
                abs(k - r["fixed"]) <= tol)
        k = int(binomial.split()[0])
        tol = spread(r["detected"])
        add(f"{name}: binomial detections of 200", k, r["detected"], f"{tol:.1f}", deciding,
            abs(k - r["detected"]) <= tol)
        k = int(completed)
        tol = spread(r["completed"])
        add(f"{name}: completed of 200", k, r["completed"], f"{tol:.1f}", False,
            abs(k - r["completed"]) <= tol)
        if predicted != "-":
            p = r["predicted"]
            q = (p * 10000 + .5) / 10001
            tol = 300 * math.sqrt(q * (1 - q) / 10000) + .5
            add(f"{name}: predicted %", predicted, f"{100 * p:.1f}", f"{tol:.2f}", False,
                abs(float(predicted.rstrip('%')) - 100 * p) <= tol)
        calls = ["excess"] if side == "excess" else ["yes" if r["detected"] >= 160 else "no"]
        if side == "excess":
            my_call, ok = "stands (excess)", call == "stands (excess)"
        else:
            kept = r["detected"] >= 160
            label = "not read" if side == "not read" else "null"
            my_call = (f"stands ({label})" if kept else
                       "weak (not read)" if side == "not read" else "WEAK (null)")
            near = abs(r["detected"] - 160) <= spread(r["detected"])
            ok = call == my_call or near
            if side == "not read":
                add(f"{name}: fixed gate untestable or control-failed", side,
                    f"fixed {r['fixed']}/20", "gate or task verdict", False,
                    r["fixed"] < 16 or key[0] == "F743")
        add(f"{name}: call", call, my_call, "exact; either if 160 is within tolerance", deciding, ok)

    # totals
    def bounds(keys):
        low = sum(mine[k]["detected"] - spread(mine[k]["detected"]) > 160 for k in keys)
        high = sum(mine[k]["detected"] + spread(mine[k]["detected"]) >= 160 for k in keys)
        return low, high

    present = [k for k in null_units if k in mine]
    point = sum(mine[k]["detected"] >= 160 for k in present)
    low, high = bounds(present)
    add("F847: null units keeping 80%", 6, point, f"{low}..{high}", True, low <= 6 <= high)
    add("F847: null units weak", 12, len(present) - point,
        f"{len(present) - high}..{len(present) - low}", True,
        len(present) - high <= 12 <= len(present) - low)
    excess = sum(c[11] == "excess" for c in published.values())
    agree = sum(k in mine and mine[k]["p"] < mine[k]["level"]
                for k, c in published.items() if c[11] == "excess")
    add("report: logged excess units (all stand)", 65, agree, "exact", False, excess == agree == 65)
    unread = sum(c[11] == "not read" for c in published.values())
    add("report: withheld units", 21, unread, "exact", False, unread == 21)
    unread_kept = sum(mine[k]["detected"] >= 160 for k, c in published.items()
                      if c[11] == "not read" and k in mine)
    add("report: withheld units that stand", 0, unread_kept, "exact", False, unread_kept == 0)

    for label, key, percent in (
            ("F847: T705 ZL3b cross-break %", ("F788", "ZL3b", "cross-break"), 53.5),
            ("F847: quire F ZL3b %", ("F800", "ZL3b", "1 / F"), 46.5),
            ("F847: quire F IT2a %", ("F800", "IT2a", "1 / F"), 35.5),
            ("report: quire A IT2a %", ("F800", "IT2a", "1 / A"), 79.5),
            ("F847: label under line ZL3b %", ("F821", "ZL3b", "label under line"), 21),
            ("F847: label under line IT2a %", ("F821", "IT2a", "label under line"), 22.5),
            ("report: F825 ZL3b %", ("F825", "ZL3b", "ring pairs"), 64),
            ("report: F825 IT2a %", ("F825", "IT2a", "ring pairs"), 62),
            ("report: F814 IT2a line n %", ("F814", "IT2a", "(ii) line n opener"), 80),
            ("F847 T1216: quire M ZL3b of 200, %", ("F800", "ZL3b", "2 / M"), 100),
            ("F847 T1216: quire M IT2a of 200, %", ("F800", "IT2a", "2 / M"), 100)):
        k = mine[key]["detected"]
        tol = spread(k) / 2
        add(label, percent, k / 2, f"{tol:.1f}", True, abs(percent - k / 2) <= tol)

    for reading in ("ZL3b", "IT2a"):
        quires = [k for k in hand1 if k[1] == reading]
        testable = [k[2][-1] for k in quires if mine[k]["detected"] >= 160]
        near = [k[2][-1] for k in quires
                if abs(mine[k]["detected"] - 160) <= spread(mine[k]["detected"])]
        add(f"F847: testable hand-1 quires {reading}", "C", " ".join(testable) or "none",
            "either for: " + (" ".join(near) or "none"), True,
            set(testable) - set(near) <= {"C"} and ("C" in testable or "C" in near))
        add(f"F847: fewer than 4 testable hand-1 quires {reading}", "<4", len(testable),
            "exact", True, len(testable) < 4)
        predicted = sum(mine[k]["predicted"] >= .8 for k in quires)
        add(f"report: hand-1 quires testable by predicted rate {reading}", 2, predicted,
            "exact", False, predicted == 2)

    groups = {}
    for key, c in published.items():
        groups.setdefault(key[0], []).append(key)
    for number, c in table(T743 / "t743.md", 8):
        finding = c[0]
        keys = [k for k in groups[finding] if k in mine]
        sides = [published[k][11] for k in keys]
        kept = [mine[k]["detected"] >= 160 for k in keys]
        got = [len(keys), sum(kept), sides.count("excess"),
               sum(s == "null" and d for s, d in zip(sides, kept)),
               sum(s == "null" and not d for s, d in zip(sides, kept)),
               sum(s == "not read" and not d for s, d in zip(sides, kept)),
               sum(published[k][5] == "testable" and mine[k]["detected"] < 160 for k in keys)]
        names = ["units", "binomial >=80%", "excess", "null kept", "null weak", "not read weak",
                 "fixed testable, binomial under 80%"]
        low, high = bounds(keys)
        near = sum(abs(mine[k]["detected"] - 160) <= spread(mine[k]["detected"]) for k in keys)
        for i, (label, theirs, value) in enumerate(zip(names, c[1:], got)):
            tol = 0 if i in (0, 2) else near
            add(f"report: {finding} {label} (t743.md:{number})", theirs, value,
                f"{tol} units near 160", False, abs(int(theirs) - value) <= tol)

    with open(ROOT / "results/t1293/checks.csv" if len(sys.argv) < 3 else sys.argv[2], "w",
              newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["name", "T743", "recount", "tolerance", "deciding", "pass"])
        writer.writerows(rows)
    fails = [r for r in rows if r[5] == "FAIL"]
    print(len(rows), "checks,", sum(r[4] == "yes" for r in rows), "deciding,", len(fails), "fail,",
          sum(r[4] == "yes" for r in fails), "deciding fail")


if __name__ == "__main__":
    main()
