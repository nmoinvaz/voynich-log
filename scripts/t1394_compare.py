#!/usr/bin/env python3
"""T1394: judge recount runs against T164/T165's printed values.

usage: t1394_compare.py DL RUNS OUT
RUNS holds first/ (blind pass), judged/, flip_*/ and draws500/ (each with recount.json).
Writes OUT/checks.csv (judged and blind first pass rows) and unstated.csv.
"""
import csv
import glob
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1394_recount as R

TARGET_DRAWS = 20
ROWS = [
    ("T164 comma spots", "count", ("t164_counts", "comma"), 2420, None),
    ("T164 excess at commas", "x", ("t164", "x"), 0.517, 0.0005),
    ("T164 excess at clear spaces", "x", ("t164", "clear"), 0.161, 0.0005),
    ("T164 excess within words", "x", ("t164", "within"), 1.456, 0.0005),
    ("T164 r", "r", ("t164",), 0.27, 0.005),
    ("T165 one-only spots", "count", ("t165_counts", "one"), 796, None),
    ("T165 excess at one-only spots", "x", ("t165", "x"), 0.503, 0.0005),
    ("T165 excess both-clear", "x", ("t165", "clear"), 0.173, 0.0005),
    ("T165 excess none", "x", ("t165", "within"), 1.417, 0.0005),
    ("T165 r", "r", ("t165",), 0.27, 0.005),
]


def judge(j):
    out = []
    for name, kind, path, target, half in ROWS:
        if kind == "count":
            own = j[path[0]][path[1]]
            out.append((name, target, own, "", "", 0, own == target))
            continue
        blk = j[path[0]]
        if kind == "x":
            own = blk["excess"][path[1]]
            se = blk["se"][path[1]]
        else:
            own = blk["r"]
            se = blk["r_se"]
        se_t = se * math.sqrt(j["draws"] / TARGET_DRAWS)
        tol = 4 * math.sqrt(se * se + se_t * se_t) + half
        out.append((name, target, own, se_t, se, tol, abs(own - target) <= tol))
    for name, key in (("T164 call undecided (.25 <= r <= .5)", "t164"), ("T165 call undecided (.25 <= r <= .5)", "t165")):
        r = j[key]["r"]
        out.append((name, "0.25 to 0.5", r, "", j[key]["r_se"], 0, 0.25 <= r <= 0.5))
    return out


def load(path):
    with open(os.path.join(path, "recount.json")) as f:
        return json.load(f)


def fmt(v):
    return "%.4f" % v if isinstance(v, float) else v


def write_checks(path, runs):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["run", "check", "target", "own", "se_target", "se_own", "tolerance", "pass", "failing_cases"])
        for run, rows, cases in runs:
            for name, target, own, se_t, se, tol, ok in rows:
                w.writerow([run, name, target, fmt(own), fmt(se_t), fmt(se), "%.4f" % tol if tol else "",
                            "yes" if ok else "no", "" if ok else cases.get(name, "")])


def spot_cases(dl, flat, judged_cfg):
    """file:line of comma and one-only spots that differ between a config and the judged config"""
    saved = dict(R.CONV)
    out = {}
    traces = {}
    for tag, cfg in (("own", flat), ("judged", judged_cfg)):
        R.CONV.update(saved)
        R.CONV.update(cfg)
        zl = R.read(os.path.join(dl, "ZL3b-n.txt"))
        it = R.read(os.path.join(dl, "IT2a-n.txt"))
        t1, t2 = [], []
        R.t164_pairs(zl, t1)
        R.t165_spots(zl, it, t2)
        traces[tag] = (t1, t2)
    R.CONV.update(saved)
    for idx, name in ((0, "T164 comma spots"), (1, "T165 one-only spots")):
        a = {t[:2]: t for t in traces["own"][idx]}
        b = {t[:2]: t for t in traces["judged"][idx]}
        extra = sorted(set(a) - set(b))
        missing = sorted(set(b) - set(a))
        cs = ["ZL3b-n.txt:%d (own only: %s|%s)" % (k[0], a[k][2], a[k][3]) for k in extra]
        cs += ["ZL3b-n.txt:%d (target only: %s|%s)" % (k[0], b[k][2], b[k][3]) for k in missing]
        out[name] = "; ".join(cs)
    return out


PRESET = {"words": "az", "apos": "glyph", "dash": "space", "marker": "rev", "shuf": "5"}


def main(dl, runs, out):
    os.makedirs(out, exist_ok=True)
    judged = load(os.path.join(runs, "judged"))
    rows = judge(judged)
    first = load(os.path.join(runs, "first"))
    cases = spot_cases(dl, first["conventions"], dict(first["conventions"], **PRESET))
    write_checks(os.path.join(out, "checks.csv"), [("judged", rows, {}), ("blind first pass", judge(first), cases)])
    # one-at-a-time flips from the judged conventions
    with open(os.path.join(out, "unstated.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["flip", "comma_spots", "one_only_spots", "T164_excess_comma", "T164_r", "T165_excess_one_only", "T165_r", "failing_rows"])
        for d in sorted(glob.glob(os.path.join(runs, "flip_*"))):
            j = load(d)
            fails = [r[0] for r in judge(j) if not r[6]]
            w.writerow([os.path.basename(d)[5:], j["t164_counts"]["comma"], j["t165_counts"]["one"],
                        "%+.4f" % j["t164"]["excess"]["x"], "%.4f" % j["t164"]["r"],
                        "%+.4f" % j["t165"]["excess"]["x"], "%.4f" % j["t165"]["r"], "; ".join(fails)])
    sys.stdout.write(open(os.path.join(out, "checks.csv")).read())
    sys.stdout.write("\nflips:\n" + open(os.path.join(out, "unstated.csv")).read())


if __name__ == "__main__":
    main(*sys.argv[1:4])
