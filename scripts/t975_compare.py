"""T975: compare the recount with T965's published tables and README.

usage: python3 -I -B t975_compare.py DATA_DIR T965_DIR OUT_DIR
OUT_DIR holds the recount's CSVs and receives checks.csv and unstated.csv.
"""
import csv
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t975_recount import RELATIVE, TALLY, below_normal, parse, write

ORDER = ("ZL3b-n", "IT2a-n", "GC2a-n", "FG2a-n", "CD2a-n")


def short(name):
    return name[:-2]


def read(folder, name):
    with open(os.path.join(folder, name + ".csv"), encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def percent(failures, units, places):
    """Exact half-even rounding of 100 * failures / units."""
    if not units:
        return ""
    scaled = round(Fraction(100 * failures, units) * 10 ** places)
    return "%d.%0*d" % (scaled // 10 ** places, places, scaled % 10 ** places)


class Edition:
    def __init__(self, data_dir, out, name):
        self.name = name
        self.loci, _ = parse(os.path.join(data_dir, name + ".txt"))
        self.by_line = {l["line"]: l for l in self.loci}
        self.keys = {(l["page"], l["number"]): l for l in self.loci}
        self.pages = list(dict.fromkeys(l["page"] for l in self.loci))
        self.exceptions = [r for r in read(out, "exceptions") if r["file"] == name]
        self.bang = [r for r in read(out, "bang") if r["file"] == name]

    def marked(self, keep):
        """Units matching keep whose preceding entry or target is a ! record."""
        previous, printed, target = {}, 0, 0
        for l in self.loci:
            before = previous.get(l["page"])
            previous[l["page"]] = l
            if l["locator"] in RELATIVE and keep(l):
                goal = self.keys.get((l["page"], l["number"] - 1))
                printed += bool(before and before["locator"] == "!")
                target += bool(goal and goal["locator"] == "!")
        return printed, target

    def extend(self, row, keep):
        """A recount tally row with T965's extra columns."""
        counts = dict(zip(TALLY, (int(row[k]) for k in TALLY))) if row else dict.fromkeys(TALLY, 0)
        found = sum(bool(e["found_in"]) and e["target"] == "missing"
                    and keep(self.by_line[int(e["file_line"])]) for e in self.exceptions)
        values = [counts[k] for k in TALLY[:5]]
        values.append(percent(counts["failures"], counts["units"], 6))
        values += [counts["missing"], counts["elsewhere"], found, *self.marked(keep)]
        return tuple(map(str, values))


def exception_row(edition, e, editions):
    def detail(record):
        if not record:
            return ("", "", "", "")
        return tuple(str(record[k]) for k in ("line", "number", "locator", "type"))

    unit = edition.by_line[int(e["file_line"])]
    before = edition.by_line[int(e["preceding_line"])] if e["preceding_line"] else None
    target = edition.keys.get((unit["page"], unit["number"] - 1))
    found = []
    for name in ORDER:
        peer = editions[name].keys.get((unit["page"], unit["number"] - 1))
        if not target and name != edition.name and peer:
            found.append(short(name) + ("!" if peer["locator"] == "!" else ""))
    listed = sorted(n for n in e["found_in"].split())
    assert target or listed == sorted(n + "-n" for n in (f.rstrip("!") for f in found))
    return (short(edition.name), unit["page"], *detail(unit), e["link"], *detail(before),
            str(unit["number"] - 1), *detail(target), " ".join(found))


def differences(ours, theirs):
    """Positional row comparison; file order is part of the claim."""
    size = max(len(ours), len(theirs))
    pad = lambda rows: rows + [None] * (size - len(rows))
    return [(a, b) for a, b in zip(pad(ours), pad(theirs)) if a != b]


def published_tables(t965, out, editions):
    checks = []

    def check(label, edition, ours, theirs, line):
        bad = differences(ours, theirs)
        cases = " ".join("%s.txt:%s" % (edition.name, line(a or b)) for a, b in bad)
        checks.append((label, edition.name, len(theirs), len(bad), cases))
        return bad

    def published(table, edition):
        return [tuple(r.values()) for r in read(t965, table) if r["file"] == short(edition.name)]

    def first_line(edition, keep):
        return next((l["line"] for l in edition.loci if keep(l)), 1)

    summary = {r["file"]: r for r in read(out, "summary")}
    pages = {(r["file"], r["page"]): r for r in read(out, "pages")}
    locators = {(r["file"], r["locator"]): r for r in read(out, "locators")}
    gate = {r["file"]: r for r in read(t965, "gate")}
    for edition in editions.values():
        name, label = edition.name, short(edition.name)
        everything = lambda l: True
        check("summary", edition, [(label, *edition.extend(summary[name], everything))],
              published("summary", edition), lambda r: first_line(edition, everything))
        check("pages", edition,
              [(label, p, *edition.extend(pages.get((name, p)), lambda l, p=p: l["page"] == p))
               for p in edition.pages],
              published("pages", edition),
              lambda r: first_line(edition, lambda l: l["page"] == r[1]))
        check("locators", edition,
              [(label, m, *edition.extend(locators[name, m], lambda l, m=m: l["locator"] == m))
               for m in RELATIVE],
              published("locators", edition),
              lambda r: first_line(edition, lambda l: l["locator"] == r[1]))
        check("exceptions", edition,
              [exception_row(edition, e, editions) for e in edition.exceptions],
              published("exceptions", edition), lambda r: r[2])
        check("zl_targets", edition,
              [(label, r["page"], str(int(r["target_number"]) + 1), r["zl_line"],
                r["target_number"] if r["zl_line"] else "", r["zl_locator"], r["zl_type"])
               for r in read(out, "zl_targets") if r["file"] == name],
              published("zl_targets", edition),
              lambda r: edition.keys[r[1], int(r[2])]["line"])
        check("bang", edition, [tuple(r.values()) for r in edition.bang],
              published("bang", edition), lambda r: r[2])
        check("gate_inventory", edition,
              [(summary[name]["pages"], summary[name]["loci"], str(len(edition.keys)))],
              [(gate[label]["pages"], gate[label]["printed"], gate[label]["unique_keys"])],
              lambda r: 1)

    fg, cd = summary["FG2a-n"], summary["CD2a-n"]
    over = any(100 * int(r["failures"]) > int(r["units"]) for r in (fg, cd))
    ours = [(fg["failures"], fg["units"], cd["failures"], cd["units"],
             "refuted" if over else "supported")]
    theirs = [tuple(r.values()) for r in read(t965, "call")]
    bad = differences(ours, theirs)
    checks.append(("call", "FG2a-n CD2a-n", len(theirs), len(bad),
                   "CD2a-n.txt:1" if bad else ""))
    return checks


def readme_checks(t965, out, editions):
    path = os.path.join(t965, "README.md")
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    summary = {short(r["file"]): r for r in read(out, "summary")}
    cd = editions["CD2a-n"]
    f49v = [e for e in cd.exceptions if e["page"] == "f49v"]
    units = [l for l in cd.loci if l["locator"] in RELATIVE]
    rest_units = sum(l["page"] != "f49v" for l in units)
    rest_failed = len(cd.exceptions) - len(f49v)
    number = lambda text: int(text.replace(",", ""))
    checks, seen = [], 0

    def claim(name, holds, where="results/t965/README.md"):
        checks.append((name, "all", 1, int(not holds), "" if holds else where))

    for line_no, line in enumerate(lines, 1):
        cells = [c.strip() for c in line.split("|")[1:-1]]
        where = "results/t965/README.md:%d" % line_no
        if len(cells) == 7 and cells[0] in summary:
            seen += 1
            row = summary[cells[0]]
            ours = [int(row[k]) for k in ("units", "correct", "wrong", "no_link", "failures")]
            holds = ours == [number(c) for c in cells[1:6]] and cells[6] == percent(
                ours[4], ours[0], 2) + "%"
            claim("readme_row_" + cells[0], holds, where)
        if len(cells) == 4 and cells[0] == "f49v":
            total = sum(l["page"] == "f49v" for l in units)
            claim("readme_f49v", [number(cells[1]), number(cells[2])] == [total, len(f49v)]
                  and len(f49v) == total and cells[3] == "100%", where)
        if len(cells) == 4 and cells[0] == "Remaining pages":
            claim("readme_remaining", [number(cells[1]), number(cells[2])]
                  == [rest_units, rest_failed]
                  and cells[3] == percent(rest_failed, rest_units, 2) + "%", where)
    claim("readme_rows_found", seen == 5)

    every = [e for edition in editions.values() for e in edition.exceptions]
    zl = editions["ZL3b-n"]
    claim("every_failure_target_missing", all(e["target"] == "missing" for e in every))
    claim("all_missing_in_ZL3b", all("ZL3b-n" in e["found_in"].split() for e in every))
    claim("no_bang_predecessor_or_target",
          all(edition.marked(lambda l: True) == (0, 0) for edition in editions.values()))
    claim("f49v_26_of_43", (len(f49v), len(cd.exceptions)) == (26, 43))
    claim("f49v_all_equals", all(e["locator"] == "=" for e in f49v))
    printed = [l["number"] for l in cd.loci if l["page"] == "f49v" and l["type"][0] == "P"]
    claim("f49v_prints_even_P", bool(printed) and all(n % 2 == 0 for n in printed))
    targets = [zl.keys.get(("f49v", int(e["number"]) - 1)) for e in f49v]
    claim("f49v_targets_odd_L0_in_ZL3b",
          all(t and t["type"] == "L0" and t["number"] % 2 for t in targets))
    claim("f49v_4_follows_2_without_3",
          any((e["number"], e["preceding_number"]) == ("4", "2") for e in f49v)
          and ("f49v", 3) not in cd.keys)
    claim("CD2a_page_initial_f41v2_f49v2",
          [(e["page"], e["number"]) for e in cd.exceptions if e["link"] == "no_link"]
          == [("f41v", "2"), ("f49v", "2")])
    return checks


def page_control(t965, editions):
    """Carrying the preceding entry across pages must change CD2a's two page-initial rows."""
    cd = editions["CD2a-n"]
    place = {l["line"]: i for i, l in enumerate(cd.loci)}
    mutated = []
    for e in cd.exceptions:
        if e["link"] == "no_link":
            before = cd.loci[place[int(e["file_line"])] - 1]
            e = dict(e, link="wrong", preceding_line=str(before["line"]))
        unit = cd.by_line[int(e["file_line"])]
        mutated.append((unit["line"], e["link"], e["preceding_line"]))
    theirs = [(int(r["source_line"]), r["status"], r["prev_line"])
              for r in read(t965, "exceptions") if r["file"] == "CD2a"]
    caught = len(differences(mutated, theirs))
    return ("control_cross_page_mutant_caught_2", "CD2a-n", 2, int(caught != 2), "")


def unstated(editions):
    per_file = lambda f: "/".join(str(f(editions[n])) for n in ORDER)
    units = lambda e: [l for l in e.loci if l["locator"] in RELATIVE]
    return [
        ("pages with no unit in the page table", "t965_score.score", "listed with zeros",
         "not listed", per_file(lambda e: len(e.pages) - len({l["page"] for l in units(e)})),
         "rows only"),
        ("rate of an empty page or locator", "t965_score.summarize", "blank", "not reported",
         per_file(lambda e: sum(not any(l["locator"] == m for l in e.loci) for m in RELATIVE)),
         "rows only"),
        ("rate format", "t965_score.summarize", "percent, 6 decimals", "not reported", "-",
         "exact counts decide"),
        ("! target as well as ! predecessor", "t965_score.summarize", "both counted", "both listed",
         per_file(lambda e: sum(l["locator"] == "!" for l in e.loci)) + " ! loci", "0 units"),
        ("found_other", "t965_score.score",
         "units with a missing target printed elsewhere", "editions listed per failure",
         per_file(lambda e: len(e.exceptions)), "equals failures"),
        ("edition order in found_in", "t962_gate.EXPECTED", "ZL IT GC FG CD", "FG CD ZL IT GC",
         "-", "string only"),
        ("target of number 1", "t965_gate.links", "look up number 0", "same",
         per_file(lambda e: sum(l["number"] == 0 for l in e.loci)) + " loci numbered 0",
         "none"),
        ("correct link", "t965_gate.links", "preceding record is the target record",
         "preceding number is n-1", per_file(lambda e: len(e.loci) - len(e.keys))
         + " repeated keys", "none"),
        ("page names", "t965_gate.LOCUS", "f followed by word characters", "any name",
         per_file(lambda e: sum(not p.startswith("f") for p in e.pages)) + " other names", "none"),
        ("empty locus text", "t965_gate.LOCUS", "counted", "same",
         per_file(lambda e: sum(not l["text"] for l in e.loci)), "as T965"),
    ]


def main(data_dir, t965, out):
    below_normal()
    editions = {name: Edition(data_dir, out, name) for name in ORDER}
    checks = published_tables(t965, out, editions)
    checks += readme_checks(t965, out, editions)
    checks.append(page_control(t965, editions))
    write(out, "checks.csv", ("check", "file", "compared", "failed", "cases"), checks)
    write(out, "unstated.csv", ("step", "source", "T965 convention", "plan default",
                                "count (ZL/IT/GC/FG/CD)", "effect"), unstated(editions))
    failed = sum(c[3] for c in checks)
    print("checks:", len(checks), "failed cases:", failed)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main(*sys.argv[1:])
