#!/usr/bin/env python3
"""T1452: the unstated-steps table, one row per convention turned back to the blind guess.

usage: t1452_unstated.py RESULTS_DIR
Reads judged/recount.json and toggle/<key>_<value>.json, writes unstated.csv.
"""
import csv
import json
import os
import sys

STEPS = [  # toggle file, step the report leaves open, reviewed code, blind guess
    ("pages_all", "Pages read", "f<n>r/v pages only (no fRos)", "every page"),
    ("parastart_page", "Paragraph start", "<%> or an @ locus", "<%> or a new page"),
    ("stream_page", "Pair scope and shuffle unit", "paragraph (the report states it for the shuffle)",
     "whole page"),
    ("chars_all", "What counts as a character", "a-z, '?', @nnn; (no spaces)",
     "every character, spaces included"),
    ("alt_one", "Width of [a:b]", "length of the first reading", "one character"),
    ("merge_0", "Marks close together", "within 2 characters on a line they are one event",
     "each mark is an event"),
    ("minlines_1", "One-line paragraphs", "dropped", "kept"),
    ("pstep_1", "Periods tried", "even P from 20 to 120", "every P"),
    ("norm_maxmean", "Null mean in S", "per P: max of R(P) / mean R(P)", "max R / mean of max R"),
    ("perm_offset", "Moving a line's pattern", "same relative place in the new line",
     "same character offset"),
    ("plant_total", "Planted event count", "each paragraph keeps its count", "one total over the text"),
    ("dip_grid", "Dip cycle", "random phase, length sd 15%", "fixed grid from the paragraph start"),
    ("lineend_chars5", "Line-end plant", "last 15% of the line", "last 5 characters"),
]
KINDS = ["dip35", "dip70", "uniform", "lineend"]


def summary(run, name):
    rows = run["rows"][name]
    v = rows["voynich"]
    ok = all(rows[k]["p"] <= .01 if k.startswith("dip") else rows[k]["p"] > .05 for k in KINDS)
    return [v["events"], v["pairs"], v["best_p"], f"{v['S']:.2f}", f"{v['p']:.4f}",
            "pass" if ok else "FAIL"]


def main():
    base = sys.argv[1]

    def load(path):
        with open(os.path.join(base, path)) as fh:
            return json.load(fh)

    with open(os.path.join(base, "unstated.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        head = ["events", "pairs", "best_p", "S", "p", "controls"]
        w.writerow(["step", "reviewed_code", "changed_to", "toggle"]
                   + [f"{n}_{h}" for n in ("ZL", "IT2a") for h in head])
        judged = load("judged/recount.json")
        w.writerow(["(judged reading)", "", "", ""]
                   + summary(judged, "ZL") + summary(judged, "IT2a"))
        for key, step, used, other in STEPS:
            run = load(f"toggle/{key}.json")
            w.writerow([step, used, other, key] + summary(run, "ZL") + summary(run, "IT2a"))


if __name__ == "__main__":
    main()
