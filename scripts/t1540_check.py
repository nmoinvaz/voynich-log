"""Compare the recount with every value T663 and F744 print, under the tolerances in plan.md."""
import csv
import json
import math
import re
import sys
from pathlib import Path

COLUMNS = ("Physical", "No-last", "Split", "Unknown", "Short", "Final", "Main")
EXTREME = 4 * math.sqrt(2) * 0.525


def tables(text):
    out = {}
    for block in text.split("\n## ")[1:]:
        title = block.split("\n", 1)[0]
        rows = [[c.strip() for c in r.split("|")[1:-1]]
                for r in block.splitlines() if r.startswith("| ")]
        out[title] = {r[0]: dict(zip(rows[0][1:], r[1:])) for r in rows[2:]}
    return out


def count_tolerance(a, b):
    if a in (0, 20) or b in (0, 20):
        p = q = (a + b + 1) / 42
    else:
        p, q = a / 20, b / 20
    return 4 * math.sqrt(20 * p * (1 - p) + 20 * q * (1 - q)) + 0.5


def main(repo, mine, out):
    got = json.loads(Path(mine).read_text())
    report = tables((repo / "results/t663/tables.md").read_text())
    readme = (repo / "results/t663/README.md").read_text()
    rows = []

    def add(name, theirs, ours, tolerance, ok, deciding="yes"):
        rows.append((name, theirs, ours, tolerance, deciding, "yes" if ok else "no"))

    def exact(name, theirs, ours):
        add(name, theirs, ours, "exact", str(theirs) == str(ours))

    def close(name, theirs, ours, tolerance):
        add(name, theirs, ours, "%.5f" % tolerance, abs(float(theirs) - ours) <= tolerance)

    def passes(name, theirs, ours):
        tolerance = count_tolerance(int(theirs), ours)
        add(name, theirs, ours, "%.2f" % tolerance, abs(int(theirs) - ours) <= tolerance)

    counts = report["Consecutive exclusions and samples"]
    shuffle = report["Within-line shuffle controls"]
    plants = report["Shortening plants"]
    if not (len(counts) == len(shuffle) == len(got) == 27 and len(plants) == 9):
        sys.exit("table sizes differ")
    for text, row in counts.items():
        for column, value in zip(COLUMNS, got[text]["counts"]):
            exact(f"{text} {column}", row[column], value)
    for text, row in shuffle.items():
        g = got[text]
        exact(f"{text} Pages", row["Pages"], g["pages"])
        exact(f"{text} Lines", row["Lines"], g["lines"])
        exact(f"{text} Word-SD", row["Word-SD"], "%.5f" % g["sd"])
        exact(f"{text} Null-SD", row["Null-SD"], "%.5f" % g["null"])
        close(f"{text} Minimum", row["Minimum"], g["low"], EXTREME * g["null"] + 0.000005)
        close(f"{text} Maximum", row["Maximum"], g["high"], EXTREME * g["null"] + 0.000005)
        passes(f"{text} shuffle passes", row["Passes"], g["passes"])
        add(f"{text} shuffle gate (>=18)", int(row["Passes"]) >= 18, g["passes"] >= 18,
            "follows the pass count",
            abs(int(row["Passes"]) - g["passes"]) <= count_tolerance(int(row["Passes"]), g["passes"]))
    for text, row in plants.items():
        p = got[text]["plant"]
        exact(f"{text} plant Units", row["Units"], p["units"])
        exact(f"{text} plant Feasible", row["Feasible"], p["feasible"])
        close(f"{text} Min-drop", row["Min-drop"], p["min_drop"],
              EXTREME * p["drop_sd"] + 0.000005)
        close(f"{text} Min-clearance", row["Min-clearance"], p["min_clearance"],
              EXTREME * p["clearance_sd"] + 0.000005)
        passes(f"{text} plant passes", row["Passes"], p["passes"])

    names = {"ZL3b A": "ZL3b-A", "ZL3b B": "ZL3b-B", "IT2a A": "IT2a-A", "IT2a B": "IT2a-B",
             "GC2a A": "GC2a-A", "GC2a B": "GC2a-B", "H12": "H12"}
    seen = 0
    for label, lines, sd, inside in re.findall(
            r"^\| (\w+(?: [AB])?) \| ([\d,]+) \| ([\d.]+) \| (\d+) / 20 \|", readme, re.M):
        g = got[names[label]]
        seen += 1
        exact(f"README {label} continuing lines", int(lines.replace(",", "")), g["lines"])
        exact(f"README {label} null SD", sd, "%.5f" % g["null"])
        passes(f"README {label} inside", inside, g["passes"])
    if seen != 7:
        sys.exit("README table not found")
    exact("README texts with null SD > .02", 20, sum(g["null"] > 0.02 for g in got.values()))
    smallest = min((got[t]["plant"] for t in plants), key=lambda p: p["min_drop"])
    close("README smallest mean decrease", "0.28428", smallest["min_drop"],
          EXTREME * smallest["drop_sd"] + 0.000005)
    for label, text, value in (("ZL A", "ZL3b-A", ".036"), ("ZL B", "ZL3b-B", ".027"),
                               ("H12", "H12", ".013")):
        exact(f"F744 {label} SD", value, ("%.3f" % got[text]["null"]).lstrip("0"))
    exact("F744 H12 lines", 7299, got["H12"]["lines"])
    voynich = [g["null"] for t, g in got.items() if "-" in t]
    exact("F744 Voynich SD range", ".027-.038",
          "-".join(("%.3f" % v).lstrip("0") for v in (min(voynich), max(voynich))))
    found = sum(got[t]["plant"]["passes"] for t in plants)
    tolerance = 4 * math.sqrt(2 * 180 * (p := (180 + found + 1) / 362) * (1 - p)) + 0.5
    add("F744 plants found of 180", 180, found, "%.2f" % tolerance, abs(180 - found) <= tolerance)
    number = sum(g["passes"] >= 18 for g in got.values())
    add("F744 texts passing the shuffle gate, of 27", 1, number, "not required (plan)",
        True, "no")
    add("call: stopped, not scored", "control-failed",
        "control-failed" if number < 27 else "scored", "at least one text fails", number < 27)

    with open(out, "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("name", "T663", "recount", "tolerance", "deciding", "pass"))
        writer.writerows(rows)
    deciding = [r for r in rows if r[4] == "yes"]
    failed = [r for r in deciding if r[5] == "no"]
    identical = sum(str(r[1]) == str(r[2]) or (
        isinstance(r[2], float) and "%.5f" % r[2] == str(r[1]).lstrip("+")) or (
        isinstance(r[2], float) and "%+.5f" % r[2] == str(r[1])) for r in deciding)
    print(f"rows {len(rows)} deciding {len(deciding)} failed {len(failed)} "
          f"identical to the printed digit {identical}")
    for r in failed:
        print("FAIL", r)
    for r in deciding:
        if r[5] == "yes" and not (str(r[1]) == str(r[2]) or (isinstance(r[2], float)
                and str(r[1]) in ("%.5f" % r[2], "%+.5f" % r[2]))):
            print("within tolerance only:", r)


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2], sys.argv[3])
