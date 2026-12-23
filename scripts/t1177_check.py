"""Cross-check the published summaries against T748's replayed site records."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "results"
OUT = ROOT / "t1177/replay"


def rows(name):
    return [[s.strip() for s in line.split("|")[1:-1]]
            for line in (OUT / name).read_text().splitlines() if line.startswith("|")]


def compare(key, actual, expected):
    if actual != expected:
        raise ValueError(f"{key} differs: {actual!r} vs {expected!r}")


with (OUT / "marks.csv").open() as stream:
    marks = list(csv.DictReader(stream))
shared = [r for r in marks if r["shared"] == "1"]
compare("sites", (len(marks), len(shared)), (379, 261))
compare("distinct sites", len({(r["ZL3b"], r["native_offset"]) for r in marks}), 379)

tables = {r[0]: r[1:] for r in rows("tables.md") if len(r) == 11 and r[1].isdigit()}
columns = list(marks[0])[3:]
compare("all witnesses", set(tables), set(columns) | {"Pre-GC"})
for r in marks:
    r["Pre-GC"] = min((r[k] for k in ("E3", "E4", "E5", "E6")), key="CPJAM".index)
for label, values in tables.items():
    cells = []
    for sample in (shared, marks):
        flags = [r[label] for r in sample]
        hits = flags.count("C")
        cells.extend([str(hits), str(sum(x in "CPJ" for x in flags)), f"{hits/len(flags):.4f}"])
    cells.extend(str(flags.count(x)) for x in "PJAM")
    compare(label, cells, values)
    compare(label + " ambiguity", flags.count("A"), 0)

graph = rows("graph.md")[2:]
compare("graph editions", [r[0] for r in graph], ["E3", "E4", "E5", "E6", "1b", "1c", "1r", "2b", "3a"])
for label, *counts in graph:
    yes, known = map(int, tables[label][:2])
    compare(label, list(map(int, counts)), [yes, known - yes, len(shared) - known])

early = {(name, offset, flag, witness[-1])
         for name, offset, flag, witness, source in rows("early.md")[2:]}
compare("early union", {(n, p) for n, p, _, _ in early},
        {(r["ZL3b"], r["native_offset"]) for r in marks if r["Pre-GC"] == "C"})
compare("early readers", sorted((flag, code) for _, _, flag, code in early),
        [("0", "U"), ("1", "N")] + [("1", "U")] * 8)
compare("Landini and ZL-only", {(n, p) for n, p, flag, code in early if code == "N" or flag == "0"},
        {("f1r.8", "31"), ("f33v.10", "20")})
exceptions = {("f14v.2", 29, "0", "P"), ("f14v.2", 35, "0", "P"),
              ("f47r.9", 4, "1", "M"), ("f47r.9", 31, "1", "M"), ("f51v.12", 16, "1", "M")}
for label in ("1b", "1c", "1r", "2b", "3a"):
    other = {(r["ZL3b"], int(r["native_offset"]), r["shared"], r[label])
             for r in marks if r[label] != "C"}
    compare(label, other, exceptions if label in ("1b", "1c") else set())

report = (ROOT / "t748/README.md").read_text().splitlines()
for line, label in enumerate(("Pre-GC", "1b", "1c", "1r", "2b", "3a"), 25):
    yes, known, _, total, covered = tables[label][:5]
    compare(label, [s.strip() for s in report[line-1].split("|")[2:-1]],
            [f"{yes}/261", known, f"{total}/379", covered])
compare("early percentage", f'{int(tables["Pre-GC"][0])/len(shared):.2%}', "3.45%")
print(f"{len(tables)} count rows, {len(graph)} graph rows, {len(early)} distinct early sites")
