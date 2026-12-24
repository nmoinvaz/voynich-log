"""Run the reviewed loaders beside the recount, unit by unit, and list the `7` breaks they skip.
Run after the blind counts were pushed. py t1604_cross.py REPO RESEARCH DL OUT"""
import csv
import json
import os
import random
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
repo, research, dl, out = sys.argv[1:5]
sys.argv = [sys.argv[0], research, os.path.join(dl, "bible"), out, dl]
import mx  # noqa: E402
import vx  # noqa: E402
import t1604_judged as judged  # noqa: E402

judged.blind.lower_priority()
mx.setup(research, dl)

rows = judged.load_chants(dl)
cache = mx.load()
cache_same = [(r["id"], r["v"]) for r in cache] == [(r[0], r[1]) for r in rows]

sample = random.Random(3).sample(cache, 20000)
theirs = {}
for row in sample:
    for page in mx.chant_text([row]):
        lines = [x for x in mx.lines([page], breaks=("sys", "page")) if x and x[0]]
        theirs[row["id"]] = [x[0][0] for x in lines]
own_sample = random.Random(3).sample(rows, 20000)
chant_diff = sum(theirs.get(i, []) != judged.staff_first_notes(v) for i, v, _ in own_sample)

voynich_diff = {}
own_pages = judged.voynich_units(os.path.join(research, "voynich_20261028/data/ZL3b-n.txt"))
for lang in "AB":
    reviewed = [[x[0][0] for x in mx.lines([p])] for p in mx.voynich_text(lang)]
    reviewed = [p for p in reviewed if len(p) >= 4]
    voynich_diff[lang] = {"reviewed_pages": len(reviewed), "own_pages": len(own_pages[lang]),
                          "same": reviewed == [g for _, g in own_pages[lang]]}


def breaks(volpiano):
    """for each new note after a `7`, where the `6` sits"""
    marks = ""
    seen = False
    kinds = []
    for c in volpiano:
        if c in "67":
            marks += c
        elif c not in judged.DROPPED and c in judged.NOTE:
            if seen and "7" in marks and "6" in marks:
                last = marks.rindex("7")
                kinds.append("6 after the last 7" if "6" in marks[last:] else "6 only before the 7")
            seen = True
            marks = ""
    return kinds


def split_unless_start_missing(volpiano):
    marks = ""
    out_notes = []
    for c in volpiano:
        if c in "67":
            marks += c
        elif c not in judged.DROPPED and c in judged.NOTE:
            start_missing = "7" in marks and "6" in marks[marks.rindex("7"):]
            if not out_notes or ("7" in marks and not start_missing):
                out_notes.append(c.lower())
            marks = ""
    return out_notes


def drop_lines_with_missing_start(volpiano):
    marks = ""
    out_notes = []
    started = False
    for c in volpiano:
        if c in "67":
            marks += c
        elif c not in judged.DROPPED and c in judged.NOTE:
            if not started or "7" in marks:
                start_missing = "7" in marks and "6" in marks[marks.rindex("7"):]
                if not start_missing:
                    out_notes.append(c.lower())
            started = True
            marks = ""
    return out_notes


cases = []
kinds = {"6 after the last 7": 0, "6 only before the 7": 0}
for ident, volpiano, line in own_sample:
    found = breaks(volpiano)
    for kind in found:
        kinds[kind] += 1
    code = judged.staff_first_notes(volpiano)
    stated = judged.staff_first_notes(volpiano, gap_hides_break=False)
    if code != stated and (len(code) >= 4 or len(stated) >= 4):
        cases.append((line, ident, len(code), len(stated), "".join(code), "".join(stated),
                      int((len(code) >= 4) != (len(stated) >= 4))))

other = {}
for name, parse in (("split_unless_start_missing", split_unless_start_missing),
                    ("drop_lines_with_missing_start", drop_lines_with_missing_start)):
    units = [(i, n) for i, v, _ in own_sample for n in [parse(v)] if len(n) >= 4]
    other[name] = judged.measure(units, judged.blind.SEED, "shuffle", exact=True)

with open(os.path.join(out, "merged_breaks.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["file_line", "chant", "lines_code", "lines_split_at_every_7", "first_notes_code",
                "first_notes_split", "changes_membership"])
    for line, *rest in sorted(cases):
        w.writerow([f"dl/cantus/csv/chant.csv:{line}"] + rest)

result = {"cache_equals_csv": cache_same, "chant_units_differing": chant_diff,
          "voynich": voynich_diff, "merged_break_kinds_in_sample": kinds,
          "chants_read_differently": len(cases),
          "membership_changes": sum(c[-1] for c in cases),
          "other_readings": other, "vx_repo": vx.REPO.name}
with open(os.path.join(out, "cross.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(result, f, indent=1)
    f.write("\n")
print(json.dumps(result, indent=1))
