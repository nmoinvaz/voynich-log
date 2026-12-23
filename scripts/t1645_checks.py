"""Set T1607's README values beside the recount. Usage: t1645_checks.py <dir with the two counts files>"""
import csv
import json
import math
import os
import sys

DIR = sys.argv[1]


def read(name):
    with open(os.path.join(DIR, name)) as fh:
        return json.load(fh)


CODE, PLAN = read("counts_code.json"), read("counts.json")
PAIRS = ("ch", "o", "t")
README = {
    "target": (0.0542, 0.0335, 0.0389), "planted_mean_D": (0.0548, 0.0331, 0.0412),
    "q99": (0.0169, 0.0189, 0.0185), "ratio": (3.21, 1.77, 2.11), "planted_pass": (20, 19, 20),
    "unplanted_pass": (1, 0, 0), "offset_pct": (1.1, -1.2, 5.8),
    "A": (0.480, 0.527, 0.550), "B": (0.427, 0.492, 0.500), "D": (0.0567, 0.0343, 0.0395),
    "p": (0.001, 0.001, 0.001), "strata": (0.0563, 0.0405, 0.0467),
    "ahead": ("19/19", "20/23", "21/25"), "bar": (13, 16, 17), "zl_D": (0.0542, 0.0335, 0.0389),
}
GROUPS = {
    "currier A": "passes fails fails", "currier B": "passes passes passes",
    "hand 1": "passes fails fails", "hand 2": "passes passes fails", "hand 3": "passes passes passes",
    "hand 4": "fails fails fails", "hand 5": "fails fails fails", "hand @": "fails fails fails",
}
ROOT2 = math.sqrt(2)


def share_tol(ht, ho, n):
    """4 SE of the difference of two shares of n draws."""
    if ht in (0, n) or ho in (0, n):
        pbar = (ht + ho + 1) / (2 * n + 2)
        return 4 * ROOT2 * math.sqrt(pbar * (1 - pbar) / n)
    a, b = ht / n, ho / n
    return 4 * math.sqrt(a * (1 - a) / n + b * (1 - b) / n)


def values(run, i, g):
    """name -> (recount, tolerance or None for exact, printed digits)."""
    m, c = run["main"][g], run["control"][g]
    q_tol = 4 * ROOT2 * m["q99_se"]
    se_mean = c["plant"]["sd"] / math.sqrt(20)
    q_t, target = README["q99"][i], c["target"]
    out = {
        "target": (target, None, 4),
        "planted_mean_D": (c["plant"]["mean_D"], 4 * ROOT2 * se_mean + 0.00005, 4),
        "offset_pct": (100 * (c["plant"]["mean_D"] / target - 1),
                       100 * 4 * ROOT2 * se_mean / target + 0.05, 1),
        "q99": (m["q99"], q_tol + 0.00005, 4),
        "ratio": (target / m["q99"], target * q_tol / q_t ** 2 + 0.005, 2),
        "p": (m["p"], share_tol(0, m["hits"], 1000) + 0.0005, 3),
        "zl_D": (run["ZL_measures"][g]["D"], None, 4),
        "ahead": (f"{m['ahead']}/{m['pairs']}", None, None),
        "bar": (m["bar"], None, None),
    }
    for name, arm in (("planted_pass", "plant"), ("unplanted_pass", "null")):
        hits = c[arm]["pass"]
        out[name] = (hits, 20 * share_tol(README[name][i], hits, 20) + 0.5, None)
    for name in ("A", "B", "D", "strata"):
        out[name] = (m[name], None, 3 if name in "AB" else 4)
    return out


def ok(target, got, tol, digits):
    if tol is not None:
        return abs(got - target) <= tol
    if digits is None:
        return got == target
    return round(got, digits) == target


def show(value, digits):
    if isinstance(value, float):
        return f"{value:.{digits + 2}f}"
    return str(value)


def word(flag):
    return "yes" if flag else "no"


def main():
    rows = []

    def add(name, target, code, plan, tol, digits, deciding, near=False):
        rows.append([name, target, show(code, digits),
                     "exact" if tol is None else f"{tol:.{(digits or 0) + 2}f}",
                     word(ok(target, code, tol, digits)), word(deciding), show(plan, digits),
                     word(ok(target, plan, tol, digits) or near)])

    def near(m):
        """A non-deciding outcome whose margin is within the q99 tolerance."""
        return abs(m["D"] - m["q99"]) <= 4 * ROOT2 * m["q99_se"] + 0.00005

    reported = ("planted_mean_D", "offset_pct", "ratio", "zl_D", "bar")
    for i, g in enumerate(PAIRS):
        code, plan = values(CODE, i, g), values(PLAN, i, g)
        for name in README:
            got, tol, digits = code[name]
            add(f"{g} {name}", README[name][i], got, plan[name][0], tol, digits, name not in reported)
        for name, fn in (("gate", lambda r: "passes" if r["control"][g]["gate"] else "control-failed"),
                         ("result", lambda r: "passes" if r["main"][g]["pass"] else "fails")):
            add(f"{g} {name}", "passes", fn(CODE), fn(PLAN), None, None, True)
        for reading in ("star", "hold", "bang"):
            add(f"{g} reading {reading}", "passes",
                *("passes" if r["readings"][reading][g]["pass"] else "fails" for r in (CODE, PLAN)),
                None, None, False, near(PLAN["readings"][reading][g]))
        for group, want in GROUPS.items():
            add(f"{g} group {group}", want.split()[i],
                *("passes" if r["groups"][group][g]["pass"] else "fails" for r in (CODE, PLAN)),
                None, None, False, near(PLAN["groups"][group][g]))
            if group in ("currier A", "currier B", "hand 1", "hand 2", "hand 3"):
                add(f"{g} group {group} D above 0", "yes",
                    *(word(r["groups"][group][g]["D"] > 0) for r in (CODE, PLAN)), None, None, False)

    def call(run):
        got = [run["control"][g]["gate"] and run["main"][g]["pass"] for g in PAIRS]
        return "supported" if all(got) else "not supported"

    add("overall call", "supported", call(CODE), call(PLAN), None, None, True)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["name", "T1607", "recount", "tolerance", "pass", "deciding", "plan_only", "plan_only_pass"])
    out.writerows(rows)
    for label, col in (("recount", 4), ("plan_only", 7)):
        fails = [r[0] for r in rows if r[col] == "no"]
        deciding = [r[0] for r in rows if r[col] == "no" and r[5] == "yes"]
        print(f"{label}: {len(rows)} rows, {len(fails)} fail, {len(deciding)} deciding fail: {fails}",
              file=sys.stderr)


main()
