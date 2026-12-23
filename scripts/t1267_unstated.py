"""Effect of each unstated step: put one choice back to the natural reading.

Usage: t1267_unstated.py REPO DL_DIR OUT_CSV SCRATCH_DIR
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1267_controls as controls
import t1267_lib as lib
from t1267_check import sections, table

TABLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "t442",
                      "t442b_tables.json")


def effect(data, printed):
    pairs = lib.testable(data["ZL3b"])
    observed = means = 0
    calls = {}
    for reading, paras in data.items():
        counts = [lib.adjacencies(paras, *p) for p in pairs]
        expected = [lib.exact_mean(paras, *p) for p in pairs]
        for pair, k, mean in zip(pairs, counts, expected):
            row = printed[reading].get(pair)
            observed += row is None or str(k) != row["Observed"]
            means += row is None or "%.6f" % mean != row["Expected"]
        raw = [lib.tails(lib.forward_distribution(paras, *p), k)[2]
               for p, k in zip(pairs, counts)]
        flags = lib.bh(raw)[1]
        excess = [k > m for k, m in zip(counts, expected)]
        moved = lib.displaced(pairs, raw, flags, excess)
        calls[reading] = {pairs[i]: excess[i] for i in range(len(pairs))
                          if flags[i] and i not in moved}
    seven = [p for p in pairs if calls["ZL3b"].get(p) and calls["GC2a"].get(p)]
    zl = data["ZL3b"]
    return [len(zl), sum(map(len, zl)), sum(len(p) - 1 for p in zl), len(pairs), observed, means,
            " ".join(sorted("%s>%s" % p for p in seven))]


def main(repo, dl, output, scratch):
    folder = os.path.join(dl, "ivtff")
    parts = sections(os.path.join(repo, "results/t658/tables.md"))
    printed = {r: {(row["Above"], row["Below"]): row for _, row in table(parts[r])}
               for r in lib.READINGS}
    cases = [
        ("none (reviewed convention)", "", {}),
        ("paragraph marks", "start at <%>, @ or a new page, <$> ignored; natural: <%> to <$>",
         {"marks": "natural"}),
        ("unreadable first word", "drop it and take the next readable word; natural: class other",
         {"unreadable": "other"}),
        ("pages without a Currier label", "left out; natural (missed in the first pass): all pages",
         {"labels": "all"}),
        ("GC2a conversion", "T442 pooled table; natural: majority ZL class per v101 glyph",
         {"gc": "majority"}),
    ]
    rows = []
    for name, convention, change in cases:
        data = {r: lib.reviewed_paragraphs(folder, r, TABLES, **change) for r in lib.READINGS}
        rows.append([name, convention] + effect(data, printed))
    data = {r: lib.paragraphs(folder, r) for r in lib.READINGS}
    rows.append(["all of the above (first pass)", "first pass"] + effect(data, printed))
    design = controls.Design(lib.reviewed_paragraphs(folder, "ZL3b", TABLES))
    os.makedirs(scratch, exist_ok=True)
    controls.joint_trials(design, scratch, controls.plant)
    with open(os.path.join(scratch, "joint.csv"), newline="") as handle:
        trials = list(csv.DictReader(handle))
    extra, left = (sum(int(t[k]) for t in trials) / len(trials) for k in ("extra", "remaining"))
    rows.append(["joint plant order", "one target at a time, paragraph then swap; natural: random "
                 "target each step, any swap. Natural gives %.3f additional calls per trial, %.3f "
                 "after displacement" % (extra, left)] + [""] * 7)
    with open(output, "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["step", "convention", "zl_paragraphs", "zl_lines", "zl_links",
                         "testable", "observed_differing", "means_differing", "excess_set"])
        writer.writerows(rows)


if __name__ == "__main__":
    main(*sys.argv[1:5])
