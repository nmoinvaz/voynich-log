"""Tally T648's committed hand-made files. Checks arithmetic only, not any judgment.

usage: t1204_recount.py REPO SNAPSHOT
"""
import collections
import csv
import re
import sys

repo, snap = sys.argv[1:3]


def rows(name):
    with open(f"{repo}/results/t648/{name}", encoding="utf-8") as h:
        return list(csv.DictReader(h))


audit = rows("audit.csv")
classes = ["supported", "overstated", "outdated", "number differs", "no source"]
print("statements", len(audit))
print("classes", {c: sum(r["class"] == c for r in audit) for c in classes})
weights = collections.Counter(r["evidence"].split(":")[0] for r in audit if r["class"] != "supported")
print("weights", dict(weights))
bounds = [(5, 37), (39, 55), (57, 73), (75, 110), (112, 149), (151, 192), (194, 249), (251, 274)]
for a, b in bounds:
    sec = [r["class"] for r in audit if a <= int(re.match(r"L(\d+)", r["location"]).group(1)) <= b]
    print("section", a, b, [sec.count(c) for c in classes], len(sec))

corr = rows("corrections.csv")
text = open(f"{snap}/STRUCTURE.md", encoding="utf-8").read()
once = [r for r in corr if text.count(r["old text"]) == 1]
spans = sorted((text.index(r["old text"]), text.index(r["old text"]) + len(r["old text"])) for r in once)
print("corrections", len(corr), "once", len(once), "overlaps", sum(a[1] > b[0] for a, b in zip(spans, spans[1:])))

flags, key = rows("control/flags.csv"), rows("control/key.csv")
lines = {k["line"] for k in key}
print("flags", len(flags), "counted", sum(f["counted"] == "yes" for f in flags), "made", len(key),
      "counted flags on a key line", sum(f["counted"] == "yes" and f["line"] in lines for f in flags))
