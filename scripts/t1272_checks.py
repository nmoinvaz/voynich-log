"""Compare every number in F837, and the other numbers in t742.md, with the recount.

usage: python3.14 -I -B t1272_checks.py REPO IVTFF_DIR OUT_CSV
Reads results/t1272/counts.json. Imports T343 and T328 (not T742) for the ZL row check.
"""
import csv
import importlib.util
import json
import math
import re
import sys

repo, data_dir, out_path = sys.argv[1:4]
sys.path.insert(0, f"{repo}/scripts")
spec = importlib.util.spec_from_file_location("recount", f"{repo}/scripts/t1272_recount.py")
recount = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recount)

with open(f"{repo}/results/t1272/counts.json", encoding="utf-8") as handle:
    counts = json.load(handle)
with open(f"{repo}/results/t442/t442b_tables.json", encoding="utf-8") as handle:
    tables = json.load(handle)
with open(f"{repo}/findings.csv", encoding="utf-8") as handle:
    number, finding = next((n, line) for n, line in enumerate(handle, 1) if line.startswith("F837,"))
with open(f"{repo}/results/t742/t742.md", encoding="utf-8") as handle:
    report = handle.read().splitlines()

F837 = f"findings.csv:{number}"
rows = []


def add(name, theirs, mine, tolerance, passed, deciding, source):
    rows.append([name, theirs, mine, tolerance, "yes" if passed else "no",
                 "yes" if deciding else "no", source])


def quoted(text):
    assert text in finding, f"not in F837: {text}"
    return F837


def exact(name, theirs, value, deciding, source):
    digits = len(theirs.split(".")[1]) if "." in theirs else 0
    mine = f"{value:.{digits}f}"
    if theirs.startswith("."):
        mine = mine.lstrip("0")
    add(name, theirs, mine, "exact", mine == theirs, deciding, source)


def half_digit(theirs):
    return 0.5 * 10 ** -len(theirs.split(".")[1])


def drawn(name, theirs, value, se, deciding, source):
    tolerance = 3 * se + half_digit(theirs)
    add(name, theirs, f"{value:.5f}", f"{tolerance:.5f}",
        abs(float(theirs) - value) <= tolerance, deciding, source)


def p_value(name, theirs, value, deciding, source):
    drawn(name, theirs, value, math.sqrt(value * (1 - value) / 10000), deciding, source)


readings = counts["readings"]
quoted("636 against 367.4 in FG2a (O/E 1.73, interval 1.64-1.82)")
quoted("427 against 243.8 in CD2a (1.75, 1.63-1.86), p .0001")
quoted("as in ZL (1.70), IT2a (1.73) and GC2a (1.72)")
for name, total, expected, oe, low, high in (
        ("FG2a", "636", "367.4", "1.73", "1.64", "1.82"),
        ("CD2a", "427", "243.8", "1.75", "1.63", "1.86")):
    entry = readings[name]
    exact(f"{name} observed total", total, entry["observed"], True, F837)
    exact(f"{name} expected", expected, entry["expected"], True, F837)
    exact(f"{name} O/E", oe, entry["oe"], True, F837)
    drawn(f"{name} interval low", low, entry["interval_low"], entry["interval_low_se"], True, F837)
    drawn(f"{name} interval high", high, entry["interval_high"], entry["interval_high_se"], True, F837)
    p_value(f"{name} p", ".0001", entry["p"], True, F837)
    rate = entry["gate_rate"]
    tolerance = 3 * math.sqrt(rate * (1 - rate) / 20)
    add(f"{name} gate detections of 20", "20", f"{20 * rate:.2f}", f"{20 * tolerance:.2f}",
        abs(1 - rate) <= tolerance, True, quoted("binomial gate (T739) 20 of 20 in both readings"))
for name, oe in (("ZL3b", "1.70"), ("IT2a", "1.73"), ("GC2a", "1.72")):
    exact(f"{name} O/E", oe, readings[name]["oe"], True, F837)
    p_value(f"{name} p", ".0001", readings[name]["p"], True, F837)

maps = counts["maps"]
exact("FG2a map share", ".990", maps["FG2a"]["share8"], True,
      quoted(".990 (FG2a, 2,338 of 2,362)"))
exact("FG2a map agreeing lines", "2338", maps["FG2a"]["agree8"], True, F837)
exact("FG2a map aligned lines", "2362", maps["FG2a"]["aligned"], True, F837)
exact("CD2a map share", ".973", maps["CD2a"]["share8"], True, quoted(".973 (CD2a)"))
quoted("258 of CD2a's 260 drawing gaps sit on lines with a ZL gap (.992)")
gaps = counts["gaps"]
exact("CD2a gaps on a ZL gap line", "258", gaps["on_zl_gap_line"], True, F837)
exact("CD2a gaps", "260", gaps["gaps"], True, F837)
exact("CD2a gap share", ".992", gaps["share"], True, F837)
exact("ZL3b total", "647", readings["ZL3b"]["observed"], True,
      quoted("ZL rows and total equal T343's and T658's (647)"))
exact("IT2a total", "648", readings["IT2a"]["observed"], True, quoted("IT2a 648 as published"))
exact("ZL3b post-stem total", "49", counts["post"]["observed"], True,
      quoted("T721's post-stem total reproduced"))
quoted("every pair above 1.3 in every reading")
lowest, where = min((o / e, f"{name} {pair}") for name, entry in readings.items()
                    for pair, (o, e) in entry["pairs"].items())
add("lowest per-pair O/E over five readings", ">1.3", f"{lowest:.3f} ({where})", "above 1.3",
    lowest > 1.3, True, F837)

# these two read REPO BIBLES OUT DL from argv when imported
dl = data_dir.rsplit("/", 1)[0]
sys.argv = [sys.argv[0], repo, f"{dl}/bible", f"{repo}/scripts", dl]
import t328_gap_junction  # noqa: E402
import t343_stem_columns  # noqa: E402

theirs = [(p[0], recount.eva_class(p[1]), recount.eva_class(p[2])) for p in
          t343_stem_columns.pairs(t328_gap_junction.lines(f"{data_dir}/ZL3b-n.txt"))[1]]
mine = recount.margin_rows(*recount.parse(f"{data_dir}/ZL3b-n.txt", recount.REVIEWED),
                           "ZL3b", tables)[0]
add("ZL3b rows equal to T343's", str(len(theirs)), str(len(mine)), "same list", theirs == mine,
    True, F837)

section = ""
for line_number, line in enumerate(report, 1):
    source = f"results/t742/t742.md:{line_number}"
    if line.startswith("#"):
        section = line
    head = re.match(r"### (FG2a|CD2a): (\d+) paragraph lines on A/B pages; (\d+) start", line)
    if head:
        stats = readings[head[1]]["stats"]
        exact(f"{head[1]} paragraph lines", head[2], stats["paragraph_lines_ab"], False, source)
        exact(f"{head[1]} lines starting past the first token", head[3],
              stats["skipped_first_token"], False, source)
    if line.startswith("#"):
        continue
    cells = [c.strip().strip("`") for c in line.strip("|").split("|")] if line.startswith("|") else []
    if not cells:
        continue
    name = cells[0]
    if section.startswith("## Seven-pair") and name in readings:
        entry = readings[name]
        exact(f"{name} rows", cells[1], entry["rows"], False, source)
        exact(f"{name} pages", cells[2], entry["pages"], False, source)
        exact(f"{name} table total", cells[3], entry["observed"], False, source)
        exact(f"{name} table expected", cells[4], entry["expected"], False, source)
        exact(f"{name} table O/E", cells[5], entry["oe"], False, source)
        low, high = cells[6].split(" to ")
        drawn(f"{name} table interval low", low, entry["interval_low"], entry["interval_low_se"],
              False, source)
        drawn(f"{name} table interval high", high, entry["interval_high"], entry["interval_high_se"],
              False, source)
        p_value(f"{name} table p", cells[7], entry["p"], False, source)
    elif section.startswith("### O/E per pair") and name in readings:
        for pair, cell in zip(("y>o", "y>d", "o>q", "d>q", "s>q", "q>ch", "q>sh"), cells[1:]):
            observed, expected = readings[name]["pairs"][pair]
            text = f"{observed}/{expected:.1f} = {observed / expected:.2f}"
            add(f"{name} {pair}", cell, text, "exact", cell == text, False, source)
    elif section.startswith("## Map check") and name in maps:
        entry = maps[name]
        for label, key, cell in zip(("aligned", "unmapped", "agree8", "share8", "share_mapped", "share12"),
                                    ("aligned", "unmapped", "agree8", "share8", "share_mapped", "share12"),
                                    cells[1:7]):
            exact(f"{name} map {label}", cell, entry[key], False, source)
    elif "confusion:" in section and name in recount.EIGHT:
        reading = section.split()[1]
        got = [maps[reading]["confusion"].get(f"{name}|{c}", 0) for c in recount.EIGHT + ["unmapped"]]
        text = " ".join(map(str, got))
        add(f"{reading} confusion row {name}", " ".join(cells[1:]), text, "exact",
            " ".join(cells[1:]) == text, False, source)
    elif section.startswith(("### FG2a:", "### CD2a:")) and len(cells) == 4 and cells[3].isdigit():
        reading = section.split()[1].rstrip(":")
        exact(f"{reading} opener unit {name}", cells[3], readings[reading]["units"].get(name, 0),
              False, source)
    elif section.startswith("## Gate") and name in readings:
        entry = readings[name]
        exact(f"{name} gate expected", cells[3], entry["expected"], False, source)
        drawn(f"{name} gate null sd", cells[4], entry["null_sd"],
              entry["null_sd"] / math.sqrt(20000), False, source)
        add(f"{name} gate cut", cells[5], str(entry["cut"]), f"{3 * entry['cut_se']:.2f}",
            abs(int(cells[5]) - entry["cut"]) <= 3 * entry["cut_se"], False, source)
        exact(f"{name} gate detected of 20", cells[8], 20 * entry["gate_rate"], False, source)
    elif section.startswith("## Controls") and name.startswith("4 "):
        value = counts["post"]
        text = f"{value['observed']}, E {value['expected']:.2f} ({value['rows']} pairs)"
        add("post-stem control row", cells[1], text, "exact", cells[1] == text, False, source)
    elif section.startswith("## Part b"):
        text = {
            "CD2a <-> gaps in paragraph lines": f"{gaps['gaps']} on {gaps['gap_lines']} lines",
            "ZL3b <-> gaps": f"{gaps['zl_gaps']} on {gaps['zl_gap_lines']} lines",
            "CD2a gaps at a ZL gap's token index":
                f"{gaps['at_zl_index']} ({gaps['at_zl_index'] / gaps['gaps']:.3f})",
            "... on lines with equal token counts":
                f"{gaps['equal_count_at_index']} of {gaps['equal_count_gaps']} "
                f"({gaps['equal_count_at_index'] / gaps['equal_count_gaps']:.3f})",
        }.get(line.strip("|").split("|")[0].strip().replace("`", ""))
        if text:
            add(line.split("|")[1].strip().replace("`", ""), cells[1], text, "exact",
                cells[1] == text, False, source)

with open(out_path, "w", encoding="utf-8", newline="") as handle:
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(["name", "T742", "recount", "tolerance", "pass", "deciding", "source"])
    writer.writerows(rows)
deciding = [r for r in rows if r[5] == "yes"]
print("checks", len(rows), "deciding", len(deciding))
print("failed deciding", [r[0] for r in deciding if r[4] == "no"])
print("failed other", [(r[0], r[1], r[2], r[6]) for r in rows if r[5] == "no" and r[4] == "no"])
