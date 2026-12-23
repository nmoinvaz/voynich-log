"""T1595: compare the committed census with T802's per-item table and first-gap counts.

Usage: t1595_compare.py CHECKS.csv
"""
import csv
import json
import sys
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"

MISMATCH = {
    "F829": "t739_gate.py:183-190 (T736 IT2a units); t736_groups.py:90-92; t721_post.py:140-141; "
            "t328_gap_junction.py:20",
}
F462_ITEM = {  # item: (this census, code lines)
    1: ("space", "t414_boot.py:186,224,41-43; t414_load.py:28"),
    2: ("space", "t414_boot.py:186,224,41-43; t414_load.py:28"),
    3: ("space", "t414_boot.py:186,224,41-43; t414_load.py:28"),
    4: ("own", "t414_boot.py:186,223,47-49; t328_gap_junction.py:20"),
    5: ("space", "t414_boot.py:186,224,41-43; t414_load.py:28"),
    6: ("own", "t414_boot.py:187,223,47-49; t328_gap_junction.py:20"),
    7: ("space", "t414_boot.py:187,224,41-43; t414_load.py:28"),
    8: ("own", "t414_boot.py:187,223,47-49; t328_gap_junction.py:20"),
}


def read(path):
    with open(RESULTS / path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def t802_class(row):
    """T802's class in this census's terms; anything it lists as resting on ZL's gaps alone is not own."""
    arm = row["it2a_arm"]
    if arm == "yes":
        return "own"
    if arm == "yes (mixed)":
        return "mixed"
    if arm == "yes (at ZL's positions)":
        return "zl-positions"
    if arm in ("no", "partly") and row["zl_alone"] == "yes":
        return "none"
    raise ValueError(f"{row['finding']}: unknown arm {arm}")


def main(out):
    mine = {r["finding"]: r for r in read("t1595/census.csv")}
    theirs = {r["finding"]: r for r in read("t802/items.csv")}
    if mine.keys() != theirs.keys():
        raise ValueError("finding sets differ")
    rows = []
    for finding, row in mine.items():
        a, b = t802_class(theirs[finding]), row["class"]
        where = "" if a == b else MISMATCH[finding]
        rows.append([finding, a, b, "yes" if a == b else "no", where])
    for item, (cls, where) in F462_ITEM.items():
        a = "own" if item in (2, 4, 6, 8) else "space"
        rows.append([f"F462 item {item}", a, cls, "yes" if a == cls else "no", "" if a == cls else where])
    with open(out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["finding", "t802_class", "t1595_class", "match", "file_line"])
        writer.writerows(rows)
    findings = rows[:len(mine)]
    print("findings", len(findings), "match", sum(r[3] == "yes" for r in findings))
    for r in rows:
        if r[3] == "no":
            print(*r, sep=" | ")
    checks = json.loads((RESULTS / "t802/checks.json").read_text(encoding="utf-8"))
    readers = {r["reader"]: r for r in read("t1595/readers.csv")}
    for theirs_key, name in (("L1_t328_lines", "t328.lines"), ("L2_t434_vlines_all", "t434.vlines")):
        a, b = checks[theirs_key], readers[name]
        print(name, "lines", a["lines"], b["lines"], "gap lines", a["first_gap_lines"], b["reader_gap"],
              "differ", a["differ"], int(b["dropped_tokens"]) + int(b["other"]))
    loci = {r["locus"] for r in read("t1595/cases.csv") if r["reader"] == "t328.lines"}
    print("t328 differing loci equal:", loci == set(checks["L1_t328_lines"]["differ_loci"]))


if __name__ == "__main__":
    main(*sys.argv[1:])
