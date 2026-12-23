"""Compare T698's published values with the recount, one row per value.

Usage: t1530_check.py ROOT RUN_DIR OUT_CSV
"""

import csv
import re
import sys
from math import comb, sqrt
from pathlib import Path

TEXTS = "ZL3b F1 D3 H1 H3 H4 H5 H7 H11 H12 H13".split()
PASSING = "H1 H7 H12 H13".split()


def table(path):
    rows, head = [], None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.startswith("|"):
            head = None
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if head is None:
            head = cells
        elif not set("".join(cells)) <= set("-: "):
            rows.append((number, dict(zip(head, cells))))
    return rows


def own_rows(run):
    out = {}
    for name in TEXTS:
        with open(run / f"{name}.tsv", encoding="utf-8") as handle:
            out[name] = {f"{r['above']}→{r['below']}": r
                         for r in csv.DictReader(handle, delimiter="\t")}
    return out


def pooled(a, b, n=20):
    return (a + b + 1) / (2 * n + 2)


def detection_tolerance(a, b):
    p = pooled(a, b)
    return 4 * sqrt(2 * p * (1 - p) / 20) * 20 + 0.5


def powered_tolerance(theirs, ours):
    variance = 0.0
    for key in set(theirs) | set(ours):
        p = pooled(theirs.get(key, 0), ours.get(key, 0))
        passing = sum(comb(20, k) * p ** k * (1 - p) ** (20 - k) for k in range(16, 21))
        variance += passing * (1 - passing)
    return 4 * sqrt(2 * variance) + 0.5


class Checks:
    def __init__(self):
        self.rows = []

    def add(self, name, target, own, deciding, source, tolerance="exact", ok=None):
        if ok is None:
            ok = str(target) == str(own)
        self.rows.append((name, target, own, tolerance, "yes" if deciding else "no",
                          "pass" if ok else "fail", source))

    def printed(self, name, target, own, deciding, source):
        """A value without draws: equal to the last printed digit."""
        if target == "unreachable":
            target = "-"
        if own in (None, "-") or target == "-":
            self.add(name, target, own, deciding, source)
            return
        step = 0.0
        mantissa, _, power = target.partition("e")
        if "." in mantissa:
            step = 10.0 ** (int(power or 0) - len(mantissa.split(".")[1]))
        elif power:
            step = 10.0 ** int(power)
        ok = abs(float(target) - float(own)) <= step / 2 * 1.000001
        self.add(name, target, own, deciding, source, "last digit", ok)


def main(root, run, out):
    root, run = Path(root), Path(run)
    old = root / "results/t698"
    own = own_rows(run)
    log = {line.split()[0]: dict(f.split("=") for f in line.split()[1:])
           for line in (run.with_suffix(".txt")).read_text().splitlines()}
    checks = Checks()
    theirs = {}
    for name in TEXTS:
        source = f"results/t698/gate/{name}.md"
        theirs[name] = {}
        seen = set()
        for number, row in table(root / source):
            pair, where = row["Pair"], f"{source}:{number}"
            seen.add(pair)
            theirs[name][pair] = int(row["Detections"])
            mine = own[name].get(pair)
            if mine is None:
                checks.add(f"{name} {pair} eligible", "yes", "no", False, where)
                continue
            checks.printed(f"{name} {pair} mean", row["Mean"], mine["mean"], False, where)
            checks.add(f"{name} {pair} target", row["Target"], mine["target"], False, where)
            checks.add(f"{name} {pair} maximum", row["Maximum"], mine["maximum"], False, where)
            checks.printed(f"{name} {pair} target p", row["Target-p"], mine["p_target"], False,
                           where)
            a, b = theirs[name][pair], int(mine["detections"])
            tolerance = detection_tolerance(a, b)
            checks.add(f"{name} {pair} detections", a, b, False, where, f"{tolerance:.2f}",
                       abs(a - b) <= tolerance)
        for pair in sorted(set(own[name]) - seen):
            checks.add(f"{name} {pair} eligible", "no", "yes", False, source)

    source = "results/t698/gate.md"
    for number, row in table(root / source):
        name = re.search(r"\[(\w+)\]", row["Text"]).group(1)
        where = f"{source}:{number}"
        for column, key in (("Eligible", "eligible"), ("Feasible", "feasible"),
                            ("Target p ≤ .05", "p05")):
            checks.add(f"{name} {column}", row[column], log[name][key], True, where)
        a, b = int(row["Powered"]), int(log[name]["powered"])
        ours = {k: int(v["detections"]) for k, v in own[name].items()}
        tolerance = powered_tolerance(theirs[name], ours)
        checks.add(f"{name} powered pairs", a, b, True, where, f"{tolerance:.2f}",
                   abs(a - b) <= tolerance)
        status = "pass" if b >= 16 else "set aside"
        checks.add(f"{name} gate", row["Status"], status, True, where)
    for pair in "y→o y→d o→q d→q s→q".split():
        a = theirs["ZL3b"][pair]
        mine = own["ZL3b"].get(pair)
        b = int(mine["detections"]) if mine else 0
        tolerance = detection_tolerance(a, b)
        checks.add(f"ZL3b {pair} detections (report)", a, b, True, "results/t698/README.md",
                   f"{tolerance:.2f}", mine is not None and abs(a - b) <= tolerance)

    source = "results/t698/tables.md"
    path = root / source
    sections = re.split(r"^## ", path.read_text(encoding="utf-8"), flags=re.M)
    lines = path.read_text(encoding="utf-8").splitlines()
    current = None
    for number, line in enumerate(lines, 1):
        if line.startswith("## "):
            current = line[3:]
        if current not in PASSING or not line.startswith("|") or "→" not in line:
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        pair = cells[0]
        mine = own[current].get(pair)
        where = f"{source}:{number}"
        if mine is None:
            checks.add(f"{current} {pair} observed row", "yes", "no", False, where)
            continue
        checks.add(f"{current} {pair} observed", cells[5], mine["observed"], False, where)
        checks.printed(f"{current} {pair} O/E", cells[6], mine["ratio"], False, where)
        checks.printed(f"{current} {pair} raw p", cells[7], mine["raw_p"], False, where)
        checks.printed(f"{current} {pair} BH p", cells[8], mine["bh_p"], False, where)
        checks.add(f"{current} {pair} call", cells[9], mine["call"], False, where)
        checks.add(f"{current} {pair} at 1.33", cells[10], mine["at_133"], False, where)

    ten = {}
    for number, line in enumerate(lines, 1):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 5 and cells[0] in PASSING and "→" in cells[4]:
            name, where = cells[0], f"{source}:{number}"
            listed = dict(re.findall(r"(\S+→\S+) \(([\d.e+-]+)\)", cells[4]))
            ten.update({(name, pair): p for pair, p in listed.items()})
            mine = {k for k, v in own[name].items() if v["at_133"] == "yes"}
            checks.add(f"{name} pairs at 1.33", " ".join(sorted(listed)),
                       " ".join(sorted(mine)), True, where)
            for pair, p in listed.items():
                checks.printed(f"{name} {pair} raw p (ten)", p,
                               own[name].get(pair, {}).get("raw_p"), True, where)
            for column, key, at in (("BH excess", "excess", 1), ("at 1.33", "at133", 2),
                                    ("at 1.33 and powered", "at133_powered", 3)):
                checks.add(f"{name} {column}", cells[at], log[name][key], True, where)
    total = sum(int(log[n]["at133"]) for n in PASSING)
    checks.add("observed pairs at 1.33", 10, total, True, "results/t698/README.md")
    checks.add("of those powered", 0, sum(int(log[n]["at133_powered"]) for n in PASSING), True,
               "results/t698/README.md")
    passing = [n for n in TEXTS[1:] if int(log[n]["powered"]) >= 16]
    checks.add("passing manuscripts", " ".join(PASSING), " ".join(passing), True,
               "results/t698/README.md")
    checks.add("set aside", 6, 10 - len(passing), True, "results/t698/README.md")
    excess = [int(log[n]["excess"]) for n in passing]
    if len(passing) < 3:
        call = "Unpowered"
    elif max(excess) < 3:
        call = "Holds"
    elif sum(e >= 7 for e in excess) * 4 >= len(excess):
        call = "Fails"
    else:
        call = "Mixed"
    checks.add("call", "Holds", call, True, "results/t698/README.md")

    with open(out, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow("name T698 recount tolerance deciding pass source".split())
        writer.writerows(checks.rows)
    for deciding in ("yes", "no"):
        group = [r for r in checks.rows if r[4] == deciding]
        print(f"deciding={deciding} rows={len(group)} failed={sum(r[5] == 'fail' for r in group)}")


if __name__ == "__main__":
    main(*sys.argv[1:])
