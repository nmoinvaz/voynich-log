#!/usr/bin/env python3
"""T1507: compare every T711 and F801 value with the recount and write checks.csv."""
import csv
import math
import sys

OUT = "results/t1507"
rec = [l.rstrip("\n").split("\t") for l in open(f"{OUT}/reviewed.tsv")]
cells = {(c[1], c[2], c[3]): c for c in rec if c[0] == "cell"}
gates = {c[1]: dict(x.split("=") for x in c[2:]) for c in rec if c[0] == "gate"}
sums = {c[1]: dict(x.split("=") for x in c[2:]) for c in rec if c[0] == "gatesum"}
owns = {c[1]: dict(x.split("=") for x in c[2:]) for c in rec if c[0] == "gateown"}
trials = {(c[1], c[2]): c[3:] for c in rec if c[0] == "trial"}
rows = []


def num(s):
    return float(s.rstrip("%"))


def half(s):
    d = s.rstrip("%").partition(".")[2]
    return 0.5 * 10 ** -len(d)


def add(name, src, target, value, tol, deciding, ok, other="", other_ok=""):
    rows.append([name, src, target, value, tol, "yes" if deciding else "no",
                 "pass" if ok else "fail", other, other_ok])


def exact(name, src, target, value, deciding=True):
    if target in ("-", "inf") or value in ("-", "inf"):
        ok = target == value
    else:
        ok = abs(num(target) - num(value)) <= half(target) * (1 + 1e-9) and (
            "." in target or num(target) == num(value))
    add(name, src, target, value, "exact", deciding, ok)


def share_tol(t, o, n):
    """4 SE of the difference between two shares of n draws each."""
    if t <= 0 or t >= 1 or o <= 0 or o >= 1 or min(t, o) <= 1 / (n + 1):
        bar = (t * n + o * n + 1) / (2 * n + 2)
        return 4 * math.sqrt(2 * bar * (1 - bar) / n)
    return 4 * math.sqrt(t * (1 - t) / n + o * (1 - o) / n)


def drawn(name, src, target, value, n, scale=1, other=None, deciding=True, pad=None):
    """A p (scale 1) or a count out of n draws (scale n)."""
    if target == "-" or value == "-":
        return add(name, src, target, value, "exact", deciding, target == value,
                   other or "", "" if other is None else ("pass" if other == target else "fail"))
    pad = half(target) if pad is None else pad

    def judge(v):
        tol = scale * share_tol(num(target) / scale, num(v) / scale, n) + pad
        return tol, abs(num(target) - num(v)) <= tol

    tol, ok = judge(value)
    add(name, src, target, value, f"{tol:.5f}", deciding, ok, other or "",
        "" if other is None else ("pass" if judge(other)[1] else "fail"))


def end(name, src, target, value, se, lo, hi, other, digits=None):
    """An interval end; se, lo and hi come from the recount's sorted draws."""
    if target == "-" or value == "-":
        return add(name, src, target, value, "exact", True, target == value, other,
                   "pass" if other == target else "fail")
    pad = half(target) if target != "inf" else 0

    def judge(v):
        if "inf" in (target, v):
            ok = target == v or (num(lo) <= num(target) <= num(hi))
            return "inf rule", ok
        tol = 4 * math.sqrt(2) * num(se) + pad
        return f"{tol:.5f}", abs(num(target) - num(v)) <= tol * (1 + 1e-9)

    tol, ok = judge(value)
    add(name, src, target, value, tol, True, ok, other, "pass" if judge(other)[1] else "fail")


def table(path):
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        c = [x.strip() for x in line.split("|")[1:-1]]
        if c and c[0] in ("ZL3b", "GC2a"):
            yield f"{path}:{n}", c


for src, c in table("results/t711/tables.md"):
    r = cells[c[0], c[1], c[2]]
    key = f"{c[0]} {c[1]} after {c[2]}"
    dash = lambda s: s.replace("—", "-")
    for label, t, v in [("pages", c[3], r[4]), ("informative", c[4], r[5]),
                        ("first marked", c[5], r[6]), ("first total", c[6], r[7]),
                        ("internal marked", c[8], r[8]), ("internal total", c[9], r[9]),
                        ("first rate", c[7], f"{100 * int(r[6]) / int(r[7]):.3f}%"),
                        ("internal rate", c[10], f"{100 * int(r[8]) / int(r[9]):.3f}%"),
                        ("OR", dash(c[11]), r[10])]:
        exact(f"{key} {label}", src, t, v)
    end(f"{key} low", src, dash(c[12]), r[11], r[12], r[13], r[14], r[21])
    end(f"{key} high", src, dash(c[13]), r[15], r[16], r[17], r[18], r[22])
    drawn(f"{key} omitted", src, c[14], r[19], 2000, 2000, r[23], pad=0.5)
    drawn(f"{key} upper p", src, dash(c[15]), r[20], 10000, 1, r[24])

trial_no = 0
for src, c in table("results/t711/gate.md"):
    if len(c) == 8 and c[7] == "yes":
        name = c[0]
        exact(f"{name} gate lines", src, c[1], gates[name]["lines"])
        exact(f"{name} gate pages", src, c[2], gates[name]["pages"])
        exact(f"{name} gate informative", src, c[3], gates[name]["informative"])
        for i, label, mine in [(4, "target reached", "reached"), (5, "false", "false"),
                               (6, "hits", "hits")]:
            drawn(f"{name} gate {label}", src, c[i], sums[name][mine], 20, 20,
                  owns[name][mine], pad=0.5)
        add(f"{name} gate testable", src, c[7], "yes" if sums[name]["testable"] == "True" else "no",
            "exact", True, sums[name]["testable"] == "True",
            "yes" if int(owns[name]["hits"]) >= 16 else "no",
            "pass" if int(owns[name]["hits"]) >= 16 else "fail")
    else:
        r = trials[c[0], c[1]]
        for i, label in enumerate(("base OR", "base p", "swaps", "bracket", "plant OR", "plant p")):
            add(f"{c[0]} trial {c[1]} {label}", src, c[2 + i], r[i], "exact", False, c[2 + i] == r[i])

src = "findings.csv:802"
z, g = cells["ZL3b", "y+t", "1"], cells["GC2a", "y+t", "1"]
for name, r, orv, low, high, p, counts, info in [
        ("ZL3b", z, "1.32", "0.66", "2.56", "0.23", (20, 248, 28, 536), "34"),
        ("GC2a", g, "1.94", "0.89", "4.40", "0.037", (21, 227, 20, 528), "32")]:
    exact(f"F801 {name} OR", src, orv, r[10])
    end(f"F801 {name} low", src, low, r[11], r[12], r[13], r[14], r[21])
    end(f"F801 {name} high", src, high, r[15], r[16], r[17], r[18], r[22])
    drawn(f"F801 {name} p", src, p, r[20], 10000, 1, r[24])
    for i, label in enumerate(("first marked", "first total", "internal marked", "internal total")):
        exact(f"F801 {name} {label}", src, str(counts[i]), r[6 + i])
    exact(f"F801 {name} informative", src, info, r[5])
    exact(f"F801 {name} y alone OR", src, "1.36" if name == "ZL3b" else "1.35",
          cells[name, "y", "1"][10])
    exact(f"F801 {name} t informative", src, "1", cells[name, "t", "1"][5])

# Call under the issue's rule.
call = []
for r in (z, g):
    v, p, lo, hi = num(r[10]), num(r[20]), num(r[11]), num(r[15])
    call.append((v > 1 and p < .05, v < 1.5 and lo <= 1 <= hi))
verdict = "gap" if all(a for a, _ in call) else "no gap" if all(b for _, b in call) else "mixed"
add("call", "results/t711/tables.md", "mixed", verdict, "exact", True, verdict == "mixed")

with open(f"{OUT}/checks.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "target_at", "T711", "recount", "tolerance", "deciding", "pass",
                "own_sampler", "own_sampler_pass"])
    w.writerows(rows)
dec = [r for r in rows if r[5] == "yes"]
print(f"rows={len(rows)} deciding={len(dec)} deciding_pass={sum(r[6] == 'pass' for r in dec)}"
      f" other={len(rows) - len(dec)} other_pass={sum(r[6] == 'pass' for r in rows if r[5] == 'no')}"
      f" own_sampler={sum(r[8] == 'pass' for r in rows)}/{sum(r[8] != '' for r in rows)}")
for r in rows:
    if "fail" in (r[6], r[8]):
        print("FAIL", r)
