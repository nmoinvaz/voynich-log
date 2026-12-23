"""T1107: assemble checks.csv from the recount outputs. Usage: t1107_report.py OUT_DIR"""
import csv
import os
import sys

out = sys.argv[1]
rows = []


def load(name):
    with open(os.path.join(out, name), newline="") as fh:
        return list(enumerate(csv.reader(fh, delimiter="\t"), 1))


for line, r in load("pass2_compare.tsv")[1:]:
    rows.append(("pass2_compare.tsv:%d" % line, "reviewed convention (T625 parse)", r[1], r[2], r[3], r[4],
                 r[5], r[6], r[7], r[8]))
for line, r in load("pass1_compare.tsv")[1:]:
    rows.append(("pass1_compare.tsv:%d" % line, "blind convention (plan only)", r[1], r[2], r[3], r[4],
                 r[5], r[6], "plan-defect" if r[7] == "FAIL" else r[7], r[8]))
with open(os.path.join(out, "controls.csv")) as fh:
    ctl = [(i, x.rstrip("\n").split(",", 2)) for i, x in enumerate(fh, 1)]
for line, r in ctl[1:]:
    rows.append(("controls.csv:%d" % line, "controls", "-", "-", "-", r[0], "-", "-", r[1], r[2]))

with open(os.path.join(out, "checks.csv"), "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["case", "convention", "draws", "reading", "unit", "quantity", "recount", "published",
                "status", "detail"])
    for r in rows:
        w.writerow(r)
