#!/usr/bin/env python3
"""T1299 exploratory: which unstated parse step moves the slot count. Standard library only.
usage: t1299_ablate.py DATA_IVTFF_DIR OUT_CSV"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1299_recount as r

blind, rev = r.CONVS["blind"], r.CONVS["reviewed"]
STEPS = ["slot", "bad_words", "apostrophe", "gap_marks", "paragraph_types"]
variants = [("blind", {}), ("reviewed", {k: rev[k] for k in STEPS})]
for s in STEPS:
    variants.append(("blind + reviewed " + s, {s: rev[s]}))
for s in STEPS:
    variants.append(("reviewed - " + s + " (blind's)", {k: rev[k] for k in STEPS if k != s} | {s: blind[s]}))
rows = ["variant,source,slots,pages,leaves,half_ratios,best_gap,t_before,t_after"]
for name, over in variants:
    for src in ("ZL3b-n", "IT2a-n"):
        cv = dict(blind)
        cv.update(over)
        res, ctx = r.analyze(os.path.join(sys.argv[1], src + ".txt"), cv, 0, random.Random(1))
        bg = [x for x in res["rows"] if x["gap"] == res["best_gap"]][0]
        rows.append('"%s",%s,%d,%d,%d,%s,"%s",%s,%s' % (name, src, res["slots"], res["pages"], res["leaves"],
                    "/".join("%.2f" % x for x in res["half_ratios"]), res["best_gap"], bg["before"], bg["after"]))
open(sys.argv[2], "w").write("\n".join(rows) + "\n")
print("\n".join(rows))
