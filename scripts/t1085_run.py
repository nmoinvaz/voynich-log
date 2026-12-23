"""T1085 recount of the T752 gate. Usage: t1085_run.py DL TABLES OUT [--set k=v ...] [--readings FG2a,CD2a]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1085_recount as R

T752 = {
    "FG2a": dict(pairs=3190, paragraphs=729, pages=194, E=458.6, sd=13.10, cut=482, mean_goal=631.0, completed=20,
                 detected=20, false=0),
    "CD2a": dict(pairs=1932, paragraphs=243, pages=131, E=289.4, sd=11.38, cut=309, mean_goal=396.9, completed=20,
                 detected=20, false=0),
}


def parse_sets(args):
    o = {}
    for a in args:
        k, v = a.split("=", 1)
        o[k] = {"True": True, "False": False}.get(v, v)
    return o


def enum_check(paras, limit=8):
    n = bad = 0
    for _, cls in paras:
        if len(cls) < 2 or len(cls) - 3 > limit:
            continue
        pm = R.enumerate_pmf(cls)
        e = sum(a * b for a, b in pm.items())
        dp = R.dp_pmf(cls)
        n += 1
        if e != R.expectation(cls) or any(abs(dp.get(a, 0.0) - float(b)) > 1e-12 for a, b in pm.items()):
            bad += 1
    return n, bad


def one(dl, tables, rd, o, with_gate=True):
    lines, paras = R.pipeline(dl, tables, rd, o)
    s = R.summary(paras, o)
    dist, mean, var, exp = R.total_distribution(paras)
    cut, tails = R.cut_from(dist)
    res = dict(s)
    res.update(loaded_lines=len(lines), E=float(exp), E_dp=mean, sd=var ** 0.5, cut=cut, tail_at_cut=tails[cut],
               tail_below_cut=tails[cut - 1])
    n_enum, n_bad = enum_check(paras)
    res.update(enum_paragraphs=n_enum, enum_mismatch=n_bad)
    if with_gate:
        g = R.gate(paras, rd, cut, float(exp))
        res["gate_trials"] = g
        res["mean_goal"] = sum(t["goal"] for t in g) / len(g)
        res["completed"] = sum(t["completed"] for t in g)
        res["detected"] = sum(t["detected"] for t in g)
        res["false"] = sum(t["false"] for t in g)
        res["intact"] = all(t["intact"] for t in g)
    return res


def main():
    R.low_priority()
    dl, tables, out = sys.argv[1:4]
    rest = sys.argv[4:]
    readings = ["FG2a", "CD2a"]
    sets = []
    i = 0
    while i < len(rest):
        if rest[i] == "--set":
            sets.append(rest[i + 1])
            i += 2
        elif rest[i] == "--readings":
            readings = rest[i + 1].split(",")
            i += 2
        else:
            i += 1
    gate = "nogate=1" not in sets
    sets = [x for x in sets if x != "nogate=1"]
    o = R.opts(**parse_sets(sets))
    result = {}
    for rd in readings:
        t0 = time.time()
        result[rd] = one(dl, tables, rd, o, gate)
        print(rd, "done", round(time.time() - t0, 1), "s", file=sys.stderr)
    with open(out, "w", newline="\n") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
        fh.write("\n")


if __name__ == "__main__":
    main()
