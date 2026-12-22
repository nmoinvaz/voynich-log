"""T968: compare the recount with T956's published tables and README.

usage: python3 -I -B t968_compare.py DATA_DIR T956_DIR OUT_DIR
OUT_DIR holds the recount's CSVs and receives checks.csv and unstated.csv.
"""
import csv
import ctypes
import os
import re
import sys

NAMES = {"ZL3b": "ZL3b-n", "IT2a": "IT2a-n", "GC2a": "GC2a-n"}
SHORT = {v: k for k, v in NAMES.items()}


def below_normal():
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def read(folder, name):
    with open(os.path.join(folder, name + ".csv"), encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write(folder, name, header, rows):
    with open(os.path.join(folder, name), "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def mine(out):
    """The recount's rows in T956's column layout, with unset written as @."""
    loci = read(out, "loci")
    events = read(out, "events")
    flags = {(r["file"], r["file_line"]): r["flag"] for r in read(out, "flags")}
    tags = {(r["file"], r["file_line"]): r["value"] for r in events if r["kind"] == "tag"}
    where, tables = {}, {}
    line_of = {(SHORT[r["file"]], "header"): r["file_line"]
               for r in events if r["kind"] == "header"}
    for r in loci:
        where[r["file"], r["locus"]] = "f115r.%s,%s%s" % (r["locus"], r["locator"], r["type"])
        line_of[SHORT[r["file"]], where[r["file"], r["locus"]]] = r["file_line"]

    tables["loci"] = []
    tables["events"] = []
    previous = {}
    for r in loci:
        key = (r["file"], r["file_line"])
        name, locator = SHORT[r["file"]], where[r["file"], r["locus"]]
        hand, tag, flag = r["hand"] or "@", tags.get(key, ""), flags.get(key, "")
        tables["loci"].append((name, locator, r["paragraph"], r["start_mark"], r["end_mark"],
                               r["tokens"], tag, hand, flag))
        if tag or flag:
            tables["events"].append((name, locator, previous.get(name, "@"), tag, hand,
                                     r["paragraph"], flag))
        previous[name] = hand

    tables["runs"] = [(SHORT[r["file"]], r["hand"] or "@", where[r["file"], r["first"]],
                       where[r["file"], r["last"]], r["lines"], r["tokens"])
                      for r in read(out, "runs")]
    paras = read(out, "paragraphs")
    tables["paragraphs"] = []
    for r in paras:
        unresolved = sum(x["file"] == r["file"] and x["paragraph"] == r["paragraph"]
                         and not x["hand"] for x in loci)
        tables["paragraphs"].append((SHORT[r["file"]], r["paragraph"], r["hand"],
                                     where[r["file"], r["first"]], where[r["file"], r["last"]],
                                     r["lines"], r["tokens"], str(unresolved)))
    hands = read(out, "hands")
    tables["hands"] = [(SHORT[r["file"]], r["hand"], r["line_lines"], r["line_tokens"],
                        r["paragraphs"], r["paragraph_lines"], r["paragraph_tokens"])
                       for r in hands]
    tables["summary"] = []
    for r in read(out, "summary"):
        own = [h for h in hands if h["file"] == r["file"]]
        total = lambda field: str(sum(int(h[field]) for h in own))
        tables["summary"].append((
            SHORT[r["file"]], r["loci"], r["p_loci"], r["p_tokens"], str(len(own)),
            r["unresolved_p_loci"], r["flags"], r["paragraphs"], r["mixed"], total("paragraphs"),
            total("line_lines"), total("line_tokens"), total("paragraph_lines"),
            total("paragraph_tokens")))
    return tables, line_of


def differences(ours, theirs):
    """Positional row comparison; file order is part of the claim."""
    size = max(len(ours), len(theirs))
    pad = lambda rows: rows + [None] * (size - len(rows))
    return [(a, b) for a, b in zip(pad(ours), pad(theirs)) if a != b]


def cite(check, row, line_of):
    """data file:line of the failing locus, or of the page header for page totals."""
    name = row[0]
    column = {"loci": 1, "events": 1, "runs": 2, "paragraphs": 3}.get(check)
    line = line_of.get((name, row[column])) if column is not None else None
    return "%s.txt:%s" % (NAMES[name], line or line_of[name, "header"])


def published_tables(t956, tables, line_of):
    checks = []
    for check in ("loci", "events", "runs", "paragraphs", "hands", "summary"):
        rows = read(t956, check)
        for name in NAMES:
            theirs = [tuple(r.values()) for r in rows if r["file"] == name]
            ours = [r for r in tables[check] if r[0] == name]
            bad = differences(ours, theirs)
            cases = [cite(check, a or b, line_of) for a, b in bad]
            checks.append((check, NAMES[name], len(theirs), len(bad), " ".join(cases)))
    return checks


def readme_checks(t956, out, tables):
    path = os.path.join(t956, "README.md")
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    summary = {r["file"]: r for r in read(out, "summary")}
    hands = {(r["file"], r["hand"]): r for r in read(out, "hands")}
    files = list(NAMES.values())
    checks, seen = [], []
    for number, line in enumerate(lines, 1):
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if len(cells) != 6 or cells[0] not in ("2", "3", "Both"):
            continue
        seen.append(cells[0])
        if cells[0] == "Both":
            span = sorted({int(summary[f]["p_loci"]) for f in files})
            count = sorted({int(summary[f]["paragraphs"]) for f in files})
            ours = ["%s lines" % "/".join(map(str, span)),
                    "%s paragraphs" % "/".join(map(str, count))]
            ours += [summary[f]["p_tokens"] for f in files]
        else:
            own = [hands[f, cells[0]] for f in files]
            paras = [r for r in read(out, "paragraphs") if r["hand"] == cells[0]]
            zl = [r for r in paras if r["file"] == files[0]]
            ours = ["%s–%s" % (zl[0]["first"], zl[-1]["last"]),
                    "%s–%s" % (zl[0]["paragraph"], zl[-1]["paragraph"])]
            ours += [r["line_tokens"] for r in own]
        wrong = sum(a != b for a, b in zip(ours, cells[1:]))
        checks.append(("readme_row_" + cells[0], "all", 5, wrong,
                       "results/t956/README.md:%d" % number if wrong else ""))
    checks.append(("readme_rows_found", "all", 3, 3 - len(seen), ""))

    def claim(name, holds):
        checks.append((name, "all", 1, int(not holds), "" if holds else "results/t956/README.md"))

    boundaries = [[(r[1], r[3], r[4]) for r in tables["paragraphs"] if r[0] == n] for n in NAMES]
    assignments = [[(r[1], r[2], r[7]) for r in tables["loci"] if r[0] == n] for n in NAMES]
    claim("all_records_are_P", all(r["loci"] == r["p_loci"] for r in summary.values()))
    claim("no_unresolved_or_flags",
          all(r["unresolved_p_loci"] == "0" and r["flags"] == "0" for r in summary.values()))
    claim("boundaries_agree", boundaries[0] == boundaries[1] == boundaries[2])
    claim("assignments_agree", assignments[0] == assignments[1] == assignments[2])
    claim("line_equals_paragraph_totals",
          all(r["line_tokens"] == r["paragraph_tokens"] and r["line_lines"] == r["paragraph_lines"]
              for r in hands.values()))
    claim("switch_at_13_paragraph_5",
          [(r["locus"], r["from_hand"], r["to_hand"], r["paragraph"])
           for r in read(out, "switches")] == [("13", "2", "3", "5")] * 3)
    claim("no_paragraph_spans_switch", all(r["mixed"] == "0" for r in summary.values()))
    loci = read(out, "loci")
    ends_fit = True
    for name in files:
        p = [r for r in loci if r["file"] == name]
        starts = [i for i, r in enumerate(p) if r["start_mark"] == "1"]
        ends = [i for i, r in enumerate(p) if r["end_mark"] == "1"]
        ends_fit &= starts == [0] + [i + 1 for i in ends[:-1]] and ends[-1] == len(p) - 1
    claim("each_end_precedes_next_start", ends_fit)
    claim("call_supported", [r["verdict"] for r in read(t956, "call")] == ["supported"]
          and not any(int(r["mixed"]) + int(r["unresolved_paragraphs"]) + int(r["flags"])
                      for r in summary.values())
          and all(len({r[2] for r in tables["paragraphs"] if r[0] == n}) >= 2 for n in NAMES))
    return checks


def late_control(t956, tables):
    """A one-locus delay must show at f115r.1 and f115r.13 in each file."""
    rows = [tuple(r.values()) for r in read(t956, "loci")]
    late, previous = [], {}
    for r in tables["loci"]:
        late.append(r[:7] + (previous.get(r[0], "@"),) + r[8:])
        previous[r[0]] = r[7]
    caught = len(differences(late, rows))
    return ("control_late_mutant_caught_6", "all", 6, int(caught != 6), "")


def features(data_dir):
    """How often f115r exercises each parse convention, per file."""
    patterns = {
        "header_H_at": None,
        "tags": r"<@H", "comments": r"<!", "alternatives": r"\[", "braces": r"\{",
        "drawing_gaps": r"<->|<~>", "commas": r",", "unreadable": r"\?", "high_codes": r"@\d{3};",
        "non_P_loci": None, "wrapped_lines": None, "first_P_without_start": None,
    }
    found = {key: [] for key in patterns}
    for name in NAMES.values():
        with open(os.path.join(data_dir, name + ".txt"), encoding="utf-8") as handle:
            lines = handle.read().splitlines()
        header = [x for x in lines if x.startswith("<f115r>")]
        body = [x for x in lines if x.startswith("<f115r.")]
        texts = [x.split(">", 1)[1] for x in body]
        for key, pattern in patterns.items():
            if pattern:
                found[key].append(sum(len(re.findall(pattern, t)) for t in texts))
        found["header_H_at"].append(sum("$H=@>" in x for x in header))
        found["non_P_loci"].append(
            sum(not re.match(r"<f115r\.\d+,.P", x) for x in body))
        found["wrapped_lines"].append(sum(x.rstrip().endswith("/") for x in body))
        found["first_P_without_start"].append(int("<%>" not in texts[0]))
    return {k: "/".join(map(str, v)) for k, v in found.items()}


def token_total(data_dir, name, drop_comma=False, drop_unreadable=False):
    total = 0
    with open(os.path.join(data_dir, name + ".txt"), encoding="utf-8") as handle:
        for line in handle.read().splitlines():
            if not line.startswith("<f115r."):
                continue
            text = re.sub(r"<!.*?>", "", line.split(">", 1)[1].strip())
            text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
            text = re.sub(r"<->|<~>", ".", text)
            text = re.sub(r"<[^>]*>|[{}\s]", "", text)
            parts = re.split(r"\." if drop_comma else r"[.,]", text)
            total += sum(bool(p) and not (drop_unreadable and "?" in p) for p in parts)
    return total


def unstated(data_dir):
    f = features(data_dir)
    totals = lambda **kw: "/".join(str(token_total(data_dir, n, **kw)) for n in NAMES.values())
    base = totals()
    rows = [
        ("missing, malformed or incompatible page header", "t956_gate.assign",
         "flag every locus of the page", "no flag", "$H=@ headers " + f["header_H_at"],
         "none"),
        ("label for unset and for flagged", "t956_gate.assign",
         "@ unset, ? flagged", "one blank value", "tags " + f["tags"], "label only"),
        ("form of a malformed tag", "t956_gate.setting",
         "any <@H not closed as <@H=v>, v in 1-5 or @", "same", "tags " + f["tags"], "none"),
        ("state after a flagged locus", "t956_gate.assign",
         "unknown until a valid tag", "same", "flags 0/0/0", "none"),
        ("flags in the census call", "t956_gate.verdict",
         "any flag blocks supported", "not considered", "flags 0/0/0", "none"),
        ("first P locus without <%>", "t956_gate.assign",
         "opens paragraph 1", "same", "cases " + f["first_P_without_start"], "none"),
        ("non-P loci in paragraphs and runs", "t956_score.score",
         "skipped", "same", "non-P loci " + f["non_P_loci"], "none"),
        ("switch locator", "t956_score.score (events)",
         "tag locus with its prior and new value", "first P locus of the new known hand",
         "tags " + f["tags"], "both give f115r.13"),
        ("wrapped or unparsed locus line", "t956_score.page_records",
         "stop the run", "flag the line", "wraps " + f["wrapped_lines"], "none"),
        ("comma as a word break", "t442_ivtff.tokens",
         "cut", "same", "commas " + f["commas"],
         "tokens %s; %s if not cut" % (base, totals(drop_comma=True))),
        ("unreadable tokens", "t442_ivtff.tokens",
         "counted", "same", "? signs " + f["unreadable"],
         "tokens %s; %s if dropped" % (base, totals(drop_unreadable=True))),
        ("alternative readings", "t442_ivtff.clean_text",
         "first alternative", "same", "brackets " + f["alternatives"], "count unchanged"),
        ("ligature braces", "t442_ivtff.clean_text",
         "braces dropped, contents kept", "same", "braces " + f["braces"], "count unchanged"),
        ("drawing gaps <-> and <~>", "t442_ivtff.tokens",
         "word break", "same", "gaps " + f["drawing_gaps"], "as T956"),
        ("comments inside a locus", "t956_gate.assign",
         "removed before tags and marks", "same", "comments " + f["comments"], "as T956"),
    ]
    return rows


def main(data_dir, t956, out):
    below_normal()
    tables, line_of = mine(out)
    checks = published_tables(t956, tables, line_of)
    checks += readme_checks(t956, out, tables)
    checks.append(late_control(t956, tables))
    write(out, "checks.csv", ("check", "file", "compared", "failed", "cases"), checks)
    write(out, "unstated.csv", ("step", "source", "T956 convention", "plan default",
                                "on f115r (ZL/IT/GC)", "effect"), unstated(data_dir))
    failed = sum(c[3] for c in checks)
    print("checks:", len(checks), "failed cases:", failed)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main(*sys.argv[1:])
