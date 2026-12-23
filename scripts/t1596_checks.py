"""Compare every number in F844, and T748's records cell by cell, with the census and replay."""
import collections
import csv
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import t1596_census as census
import t1596_replay as replay

root, dl = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
out = root / "results/t1596"
README, FINDINGS = "results/t748/README.md", "findings.csv"
EARLIER = {"E3": "16e3", "E4": "16e4", "E5": "16e5", "E6": "16e6"}


def table(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def line_of(path, pattern):
    for number, line in enumerate((root / path).read_text().splitlines(), 1):
        if re.search(pattern, line):
            return f"{path}:{number}"
    raise ValueError(f"{pattern} not in {path}")


class Run:
    """The numbers of one census folder."""

    def __init__(self, folder):
        self.folder = folder
        self.counts = {r["witness"]: r for r in table(folder / "counts.csv")}
        self.loci = table(folder / "loci.csv")
        self.census = table(folder / "census.csv")
        self.missing = table(folder / "exceptions.csv")

    def count(self, witness, column):
        return int(self.counts[witness][column])

    def positives(self, reader, shared):
        return len({(r["locus"], r["offset"]) for r in self.loci
                    if r["reader"] == reader and r["code"] == "C" and r["shared"] == shared
                    and r["file"].startswith("16e")})

    def exceptions(self, witness):
        return " ".join(f"{r['locus']}:{r['offset']}" for r in self.missing if r["witness"] == witness)

    def periods(self, witness):
        return " ".join(f"{r['locus']}:{r['offset']}" for r in self.census if r[witness] == "P")


def numbers():
    """Name, T748's value, where T748 states it and how a run gives it."""
    f844 = line_of(FINDINGS, "^F844,")
    cell = lambda w, c: (lambda run: run.count(w, c))
    rows = [
        ("shared marks", 261, f844, cell("1998", "shared_sites")),
        ("1998 shared comparable", 244, f844, cell("1998", "shared_known")),
        ("1998 shared commas", 9, f844, cell("1998", "shared_C")),
        ("Stolfi shared positives", 8, f844, lambda run: run.positives("U", "1")),
        ("Landini shared positives", 1, f844, lambda run: run.positives("N", "1")),
        ("ZL commas", 379, f844, cell("1998", "all_sites")),
        ("1998 ZL commas found", 10, f844, cell("1998", "all_C")),
        ("1998 ZL commas comparable", 353, f844, cell("1998", "all_known")),
    ]
    for name, shared, found in (("1b", 258, 374), ("1c", 258, 374), ("1r", 261, 379),
                                ("2b", 261, 379), ("3a", 261, 379)):
        rows += [(f"{name} shared commas", shared, f844, cell(name, "shared_C")),
                 (f"{name} shared sites", 261, f844, cell(name, "shared_sites")),
                 (f"{name} ZL commas", found, f844, cell(name, "all_C")),
                 (f"{name} ZL sites", 379, f844, cell(name, "all_sites"))]
    rows.append(("1b shared comparable", 258, f844, cell("1b", "shared_known")))
    at = lambda text: line_of(README, text)
    rows += [
        ("1b ZL commas comparable", 376, at(r"\| ZL 1b"), cell("1b", "all_known")),
        ("1c ZL commas comparable", 376, at(r"\| ZL 1c"), cell("1c", "all_known")),
        ("1998 shared percent", "3.45", at("3.45%"),
         lambda run: f"{100 * run.count('1998', 'shared_C') / run.count('1998', 'shared_sites'):.2f}"),
        ("Takahashi comparable shared", 218, at("aligns at 218"), cell("reader_H", "shared_known")),
        ("Takahashi shared commas", 0, at("supplies\\s*$|aligns at 218"), cell("reader_H", "shared_C")),
        ("Zandbergen comparable shared", 0, at("aligns at none"), cell("reader_Z", "shared_known")),
        ("Stolfi ZL-only positives", "f33v.10:20", at("f33v.10"),
         lambda run: " ".join(sorted({f"{r['locus']}:{r['offset']}" for r in run.loci
                                      if r["reader"] == "U" and r["code"] == "C" and r["shared"] == "0"
                                      and r["file"].startswith("16e")}))),
        ("1b exceptions", "f47r.9:4 f47r.9:31 f51v.12:16", at(r"\| f47r.9"), lambda run: run.exceptions("1b")),
        ("1c exceptions", "f47r.9:4 f47r.9:31 f51v.12:16", at(r"\| f51v.12"), lambda run: run.exceptions("1c")),
        ("1b periods", "f14v.2:29 f14v.2:35", at(r"\| f14v.2"), lambda run: run.periods("1b")),
        ("1c periods", "f14v.2:29 f14v.2:35", at(r"\| f14v.2"), lambda run: run.periods("1c")),
        ("ambiguous site results", 0, at("No witness had an ambiguous"),
         lambda run: sum(int(r["all_A"]) for r in run.counts.values())),
    ]
    return rows


def records(found):
    """Compare marks.csv, loci.csv, tables.md, early.md and the file inventory."""
    lines, sites, per_witness = found
    rows = []

    def add(name, theirs, mine, where):
        rows.append((name, theirs, mine, where))

    keys = {(label, reader): f"{label}-{reader}" for label, reader in per_witness if label in EARLIER.values()}
    names = {v: k for k, v in EARLIER.items()}
    keys = {(label, reader): f"{names[label]}-{reader}" for label, reader in keys}
    keys |= {k: k[0] for k in per_witness if k[1] == "ZL"}
    marks = {(r["ZL3b"], int(r["native_offset"])): r for r in table(root / "results/t748/marks.csv")}
    union, _counts = census.tally(sites, per_witness)
    total = equal = 0
    for i, (locus, offset, shared) in enumerate(sites):
        row = marks.get((locus, offset))
        if row is None:
            continue
        mine = {keys[k]: column[i][0] for k, column in per_witness.items()}
        mine |= {k: union[v][i] for k, v in EARLIER.items()} | {"shared": str(shared)}
        for column, value in mine.items():
            total += 1
            equal += row[column] == value
    add("marks.csv cells equal", sum(len(r) - 2 for r in marks.values()), equal, "results/t748/marks.csv:1")
    add("marks.csv cells compared", sum(len(r) - 2 for r in marks.values()), total, "results/t748/marks.csv:1")

    trace = {(r["ZL3b"], r["witness"]): (r["status"], r["source_at_start"])
             for r in table(root / "results/t748/loci.csv")}
    index = {}
    for i, (locus, _o, _s) in enumerate(sites):
        index.setdefault(locus, i)
    same = 0
    for locus, i in index.items():
        for key, column in per_witness.items():
            code, hits = column[i]
            status = {"A": "ambiguous", "M": "missing"}.get(code, "unique")
            refs = " ".join(f"{where}@{start}" for where, start, _cuts in hits)
            old, old_refs = trace.get((locus, keys[key]), ("", ""))
            if key[1] == "ZL":
                refs = " ".join(f"{where}@{start}" for where, start, _cuts in hits)
                old_refs = old_refs.replace(",", "")
            same += (old, old_refs) == (status, refs)
    add("loci.csv rows equal", len(trace), same, "results/t748/loci.csv:1")

    early = {(r[0], r[1], r[3]) for r in (
        [c.strip() for c in line.strip("|").split("|")]
        for line in (root / "results/t748/early.md").read_text().splitlines() if line.startswith("| f"))}
    mine = {(locus, str(offset), keys[k]) for k, column in per_witness.items() if k[1] != "ZL"
            for (locus, offset, _s), (code, _h) in zip(sites, column) if code == "C"}
    add("early.md positives", len(early), len(early & mine) if early == mine else len(mine), "results/t748/early.md:5")

    columns = dict(union)
    columns |= {keys[k]: [c for c, _h in v] for k, v in per_witness.items()}
    columns["Pre-GC"] = union["1998"]
    columns |= {k: union[v] for k, v in EARLIER.items()}
    text = (root / "results/t748/tables.md").read_text().splitlines()
    total = equal = 0
    history = ["1b", "1c", "1r", "2b", "3a"]
    for line in text:
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 12 and cells[0] in columns:
            column = columns[cells[0]]
            shared = collections.Counter(c for c, s in zip(column, sites) if s[2])
            every = collections.Counter(column)
            known, all_known = sum(shared[c] for c in "CPJ"), sum(every[c] for c in "CPJ")
            mine = [shared["C"], known, f"{shared['C'] / 261:.4f}", every["C"], all_known,
                    f"{every['C'] / 379:.4f}", every["P"], every["J"], every["A"], every["M"]]
            mine = [str(v) for v in mine]
            total += 1
            equal += mine == cells[1:11] if len(cells) == 11 else mine == cells[1:]
        elif len(cells) == 11 and cells[0] in columns:
            column = columns[cells[0]]
            shared = collections.Counter(c for c, s in zip(column, sites) if s[2])
            every = collections.Counter(column)
            mine = [shared["C"], sum(shared[c] for c in "CPJ"), f"{shared['C'] / 261:.4f}", every["C"],
                    sum(every[c] for c in "CPJ"), f"{every['C'] / 379:.4f}", *(every[c] for c in "PJAM")]
            total += 1
            equal += [str(v) for v in mine] == cells[1:]
        elif len(cells) == 6 and cells[0] in history:
            a = union[cells[0]]
            b = union[cells[1]] if cells[1] in union else ["C"] * len(sites)
            known = [(u, v) for u, v in zip(a, b) if u in "CPJ" and v in "CPJ"]
            mine = [len(known), sum(u != "C" and v == "C" for u, v in known),
                    sum(u == "C" and v != "C" for u, v in known), known.count(("C", "C"))]
            total += 1
            equal += [str(v) for v in mine] == cells[2:]
    stated = sum(line.startswith("| ") and not line.startswith(("| ---", "| Witness", "| From"))
                 for line in text)
    add("tables.md rows compared", stated, total, "results/t748/tables.md:1")
    add("tables.md rows equal", stated, equal, "results/t748/tables.md:1")

    for label, file in census.EDITIONS.items():
        named = sum(r[0] == "fRos" for r in census.ivtff(dl / "t748_zl" / file))
        add(f"{label} Rosettes records", 160, named, line_of(README, "160 named Rosettes"))
    return rows


def difference():
    """List the sites in only one of the two samples, with the line that holds each."""
    paths = {"results/t748/marks.csv": ("ZL3b", "native_offset"),
             "results/t1596/census.csv": ("locus", "offset")}
    held = [{(r[a], r[b]): (number, r["shared"]) for number, r in enumerate(table(root / path), 2)}
            for path, (a, b) in paths.items()]
    census.write(out / "sample_diff.csv", ["locus", "offset", "shared", "only_in", "file_line"],
                 [(*site, held[i][site][1], who, f"{path}:{held[i][site][0]}")
                  for i, (who, path) in enumerate(zip(("T748", "re-audit"), paths))
                  for site in held[i] if site not in held[1 - i]])


def main():
    census.control()
    runs = [Run(out), Run(out / "replay")]
    rows = []
    for name, want, where, get in numbers():
        rows.append((name, want, get(runs[0]), get(runs[1]), where))
    found = []
    for build, rule in ((census.build, census.load_rule(root)), (replay.build, None)):
        lines = build(root, dl, rule)
        found.append(records((lines, *census.search(lines, dl))))
    for first, second in zip(*found, strict=True):
        rows.append((first[0], first[1], first[2], second[2], first[3]))
    census.write(out / "checks.csv", ["name", "T748", "re-audit", "pass", "replay", "replay_pass", "stated_at"],
                 [(n, w, a, "yes" if str(w) == str(a) else "no", b, "yes" if str(w) == str(b) else "no", at)
                  for n, w, a, b, at in rows])
    difference()
    for index, label in ((2, "re-audit"), (3, "replay")):
        failed = [r for r in rows if str(r[1]) != str(r[index])]
        print(label, "checks", len(rows), "failed", len(failed))
        for r in failed:
            print("   ", r[0], "T748", str(r[1])[:40], "here", str(r[index])[:60])


if __name__ == "__main__":
    main()
