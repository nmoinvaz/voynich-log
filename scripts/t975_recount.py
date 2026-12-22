"""T975: rebuild T965's locator-target census from the transcriptions alone.

usage: python3 -I -B t975_recount.py DATA_DIR OUT_DIR
"""
import csv
import ctypes
import hashlib
import os
import re
import sys

FILES = ("FG2a-n", "CD2a-n", "ZL3b-n", "IT2a-n", "GC2a-n")
DECIDING = ("FG2a-n", "CD2a-n")
RELATIVE = "+*=~&/"
HEADER = re.compile(r"^<([^.,>]+)>(?:\s|$)")
LOCUS = re.compile(r"^<([^.,>]+)\.([^,>]+),([@+*=~&/!])([A-Za-z]\w?)>(.*)$")
TALLY = ("units", "correct", "wrong", "no_link", "failures", "missing", "elsewhere")


def below_normal():
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def parse(path):
    loci, flags, page = [], [], None
    with open(path, encoding="utf-8", newline="") as handle:
        lines = handle.read().split("\n")
    for line_no, line in enumerate(lines, 1):
        line = line.rstrip("\r")
        if not line.strip() or line.startswith("#"):
            continue
        head = HEADER.match(line)
        if head:
            page = head[1]
            continue
        m = LOCUS.match(line)
        if not m:
            flags.append((line_no, "unparsed line"))
            continue
        if m[1] != page:
            flags.append((line_no, "locus outside its page"))
        if not m[2].isdigit():
            flags.append((line_no, "non-numeric number"))
            continue
        if m[5].rstrip().endswith("/"):
            flags.append((line_no, "wrapped line"))
        loci.append({"page": m[1], "number": int(m[2]), "locator": m[3], "type": m[4],
                     "line": line_no, "text": m[5].strip()})
    return loci, flags


def census(loci, flags):
    """One record per relative-locator unit, plus the page and number index."""
    index, previous, units = {}, {}, []
    for locus in loci:
        key = locus["page"], locus["number"]
        if key in index:
            flags.append((locus["line"], "repeated page and number"))
        index[key] = locus
    for locus in loci:
        before = previous.get(locus["page"])
        previous[locus["page"]] = locus
        if locus["locator"] not in RELATIVE:
            continue
        target = index.get((locus["page"], locus["number"] - 1))
        if before is None:
            link = "no_link"
        elif before["number"] == locus["number"] - 1:
            link = "correct"
        else:
            link = "wrong"
        if link == "correct":
            state = "preceding"
        else:
            state = "elsewhere" if target else "missing"
        units.append({"locus": locus, "before": before, "target": target,
                      "link": link, "state": state})
    return units, index


def tally(units):
    count = dict.fromkeys(TALLY, 0)
    for unit in units:
        count["units"] += 1
        count[unit["link"]] += 1
        if unit["link"] != "correct":
            count["failures"] += 1
            count[unit["state"]] += 1
    return [count[k] for k in TALLY]


def grouped(units, field):
    groups = {}
    for unit in units:
        groups.setdefault(unit["locus"][field], []).append(unit)
    return groups


def write(out_dir, name, header, rows):
    with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main(data_dir, out_dir):
    below_normal()
    os.makedirs(out_dir, exist_ok=True)
    inputs, files = [], {}
    for name in FILES:
        path = os.path.join(data_dir, name + ".txt")
        with open(path, "rb") as handle:
            inputs.append((name, hashlib.sha256(handle.read()).hexdigest()))
        loci, flags = parse(path)
        units, index = census(loci, flags)
        files[name] = loci, flags, units, index

    summary, locators, pages, exceptions, bang, flag_rows = [], [], [], [], [], []
    for name in FILES:
        loci, flags, units, _ = files[name]
        flag_rows += [(name,) + f for f in flags]
        summary.append([name, len(loci), len({l["page"] for l in loci})] + tally(units)
                       + [len(flags)])
        by_locator = grouped(units, "locator")
        locators += [[name, mark] + tally(by_locator.get(mark, [])) for mark in RELATIVE]
        pages += [[name, page] + tally(group) for page, group in grouped(units, "page").items()]
        for unit in units:
            locus, before = unit["locus"], unit["before"]
            marked = [r for r in (before, unit["target"]) if r and r["locator"] == "!"]
            if marked:
                bang.append((name, locus["page"], locus["number"], locus["line"],
                             marked[0]["line"]))
            if unit["link"] == "correct":
                continue
            key = locus["page"], locus["number"] - 1
            found = [other for other in FILES if other != name and key in files[other][3]]
            exceptions.append((
                name, locus["page"], locus["line"], locus["number"], locus["locator"],
                locus["type"], before["number"] if before else "",
                before["line"] if before else "", unit["link"], unit["state"], " ".join(found)))

    zl = files["ZL3b-n"][3]
    targets = []
    for row in exceptions:
        record = zl.get((row[1], row[3] - 1))
        targets.append((row[0], row[1], row[3] - 1,
                        record["locator"] if record else "", record["type"] if record else "",
                        record["line"] if record else ""))

    write(out_dir, "inputs.csv", ("file", "sha256"), inputs)
    write(out_dir, "summary.csv", ("file", "loci", "pages") + TALLY + ("flags",), summary)
    write(out_dir, "locators.csv", ("file", "locator") + TALLY, locators)
    write(out_dir, "pages.csv", ("file", "page") + TALLY, pages)
    write(out_dir, "exceptions.csv", ("file", "page", "file_line", "number", "locator", "type",
                                      "preceding_number", "preceding_line", "link", "target",
                                      "found_in"), exceptions)
    write(out_dir, "zl_targets.csv", ("file", "page", "target_number", "zl_locator", "zl_type",
                                      "zl_line"), targets)
    write(out_dir, "bang.csv", ("file", "page", "number", "file_line", "bang_line"), bang)
    write(out_dir, "flags.csv", ("file", "file_line", "flag"), flag_rows)

    deciding = [r for r in summary if r[0] in DECIDING]
    if any(100 * r[7] > r[3] for r in deciding):
        call = "refuted"
    else:
        call = "supported" if all(r[3] for r in deciding) else "undecided"
    print("census call:", call)


if __name__ == "__main__":
    main(*sys.argv[1:])
