#!/usr/bin/env python3
"""Compare T422b, its summary row and F478 with the recount.
Usage: t1450_checks.py REPO recount.json checks.csv"""
import csv
import json
import math
import re
import sys
from pathlib import Path

repo, src, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
res = json.loads(Path(src).read_text())
R, B = res["reviewed"], res["blind"]
report = (repo / "results/t422b/t422b.md").read_text()
runlog = (repo / "results/t422b/run.log").read_text()
rows = []


def add(name, target, mine, tol, deciding, ok, blind=""):
    rows.append([name, target, mine, tol, "yes" if deciding else "no", "yes" if ok else "no", blind])


def exact(name, target, value, deciding, blind=None):
    digits = len(target.split(".")[1]) if "." in target else 0
    own = f"{value:.{digits}f}"
    ok = own.lstrip("0") == target.lstrip("0")
    add(name, target, own, "exact", deciding, ok,
        "" if blind is None else f"{blind:.{digits}f}")


def near(name, target, value, se, deciding, blind=None):
    tol = 4 * se + .005
    add(name, target, f"{value:.2f}", f"{tol:.3f}", deciding,
        abs(float(target) - value) <= tol + 1e-9, "" if blind is None else f"{blind:.2f}")


def row(label, key, ref_rate, ref_n, rate, n, orr, lo, hi, word, decide):
    c, b = R["voynich"][key], B["voynich"].get(key)
    g = lambda k: b[k] if b else None
    exact(f"{label} reference rate", ref_rate, c["ref_rate"], decide, g("ref_rate"))
    exact(f"{label} reference n", ref_n, c["ref_n"], decide, g("ref_n"))
    exact(f"{label} rate", rate, c["rate"], decide, g("rate"))
    exact(f"{label} n", n, c["n"], decide, g("n"))
    exact(f"{label} OR", orr, c["or"], decide, g("or"))
    near(f"{label} CI low", lo, c["lo"], math.sqrt(2) * c["se_lo"], decide, g("lo"))
    near(f"{label} CI high", hi, c["hi"], math.sqrt(2) * c["se_hi"], decide, g("hi"))
    if word != "descriptive":
        add(f"{label} reading", word, c["reading"], "exact", decide, word == c["reading"],
            g("reading") or "")


LINES = {"non-final gap lines (scored)": "gap", "non-final gap lines": "gap",
         "paragraph-final gap lines": "final"}
for line in report.splitlines():
    f = [x.strip() for x in line.strip("|").split("|")]
    if len(f) != 8 or f[0] == "Lines" or f[0].startswith("-"):
        continue
    ref = re.match(r"([\d.]+) \((\d+)\)", f[2])
    rate = re.match(r"([\d.]+) \((\d+)\)", f[4])
    if not ref:
        continue
    lo, hi = f[6].split(" to ")
    if f[0].startswith("lead"):
        key, decide = "lead k1", False
    else:
        kind = LINES[f[0]]
        key = f"final {f[3]}" if kind == "final" else f"gap {f[1]} {f[3]}"
        decide = f[0].endswith("(scored)") and f[3] in ("k1m", "k1s")
    row(f"report {key}", key, ref[1], ref[2], rate[1], rate[2], f[5], lo, hi, f[7], decide)

# F478 and the summary row restate report cells
for name, key, field, target, decide in (
        ("F478 margin OR", "gap A+B k1m", "or", "2.59", True),
        ("F478 margin n", "gap A+B k1m", "n", "477", True),
        ("F478 stem OR", "gap A+B k1s", "or", "1.40", True),
        ("F478 A stem OR", "gap A k1s", "or", "1.81", True),
        ("F478 B stem OR", "gap B k1s", "or", ".86", True),
        ("F478 recto OR", "side r", "or", "2.14", True),
        ("F478 verso OR", "side v", "or", "2.49", True),
        ("F478 5+ last word OR", "long5", "or", "1.85", False),
        ("summary margin rate", "gap A+B k1m", "rate", ".153", False),
        ("summary reference rate", "gap A+B k1m", "ref_rate", ".069", False),
        ("summary after stem OR", "gap A+B kp", "or", "1.22", False),
        ("summary penultimate OR", "gap A+B k2s", "or", "1.24", False),
        ("summary lead OR", "lead k1", "or", "2.27", False)):
    exact(name, target, R["voynich"][key][field], decide, B["voynich"][key][field])
for name, key, lo, hi, decide in (
        ("F478 margin", "gap A+B k1m", "1.73", "3.88", True),
        ("F478 stem", "gap A+B k1s", ".93", "2.16", True),
        ("F478 recto", "side r", "1.77", "2.59", True),
        ("F478 verso", "side v", "1.93", "3.09", True),
        ("summary A stem", "gap A k1s", "1.09", "3.28", False),
        ("summary B stem", "gap B k1s", ".26", "1.71", False),
        ("summary lead", "lead k1", "1.95", "2.65", False),
        ("summary 5+ last word", "long5", "1.37", "2.42", False)):
    c, b = R["voynich"][key], B["voynich"][key]
    near(f"{name} CI low", lo, c["lo"], math.sqrt(2) * c["se_lo"], decide, b["lo"])
    near(f"{name} CI high", hi, c["hi"], math.sqrt(2) * c["se_hi"], decide, b["hi"])

fine = R["voynich"]["fine strata"]
exact("F478 fine stem strata", "528", fine["total"], False, B["voynich"]["fine strata"]["total"])
exact("F478 fine strata with reference (all reference)", "68", fine["with_ref"], False,
      B["voynich"]["fine strata"]["with_ref"])
exact("F478 fine strata with reference (lines without gaps)", "68",
      fine["with_ref_nogap_lines_only"], False,
      B["voynich"]["fine strata"]["with_ref_nogap_lines_only"])

# single control runs
for line in runlog.splitlines():
    m = re.match(r"(negative|doubled rate) (\d) \['(.*)', '(.*)'\]", line)
    if not m:
        continue
    kind = m[1].split()[0]
    for pos, text in (("k1m", m[3]), ("k1s", m[4])):
        c = R["controls"][f"{kind} {pos}"]
        for i, (part, target) in enumerate(zip(("OR", "CI low", "CI high"),
                                               re.findall(r"\d+\.\d+", text))):
            near(f"{kind} run {int(m[2]) + 1} {pos} {part} (own: mean of 200)", target,
                 c["mean"][i], c["sd"][i] * math.sqrt(1 + 1 / 200), False,
                 B["controls"][f"{kind} {pos}"]["mean"][i])

for kind, target in (("negative", 0), ("doubled", 10)):
    for pos in ("k1m", "k1s"):
        c = R["controls"][f"{kind} {pos}"]
        p = (target + c["hits200"] + 1) / (10 + 200 + 2)
        tol = 4 * math.sqrt(p * (1 - p) * (1 / 10 + 1 / 200))
        add(f"{kind} {pos} supported of 10 (own: share of 200)", str(target),
            f"{c['hits200'] / 20:.2f}", f"{10 * tol:.2f}", False,
            abs(target / 10 - c["hits200"] / 200) <= tol,
            f"{B['controls'][kind + ' ' + pos]['hits200'] / 20:.2f}")
        ok = c["of10"] <= 1 if kind == "negative" else c["of10"] >= 8
        add(f"{kind} {pos} control outcome", "at most 1 of 10" if kind == "negative"
            else "at least 8 of 10", f"{c['of10']} of 10", "bar", True, ok,
            f"{B['controls'][kind + ' ' + pos]['of10']} of 10")

k1m, k1s = (R["voynich"][f"gap A+B {p}"]["reading"] for p in ("k1m", "k1s"))
add("verdict line", "margin holds; stem undecided", f"k1m {k1m}; k1s {k1s}", "exact", True,
    (k1m, k1s) == ("supported", "undecided"))

with open(out, "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["name", "T422", "recount", "tolerance", "deciding", "pass", "blind"])
    w.writerows(rows)
dec = [r for r in rows if r[4] == "yes"]
print("rows", len(rows), "deciding", len(dec), "deciding failed", sum(r[5] == "no" for r in dec),
      "other failed", sum(r[5] == "no" for r in rows if r[4] == "no"))
for r in rows:
    if r[5] == "no":
        print("FAIL", r)
