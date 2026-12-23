"""Compare the numbers written in T715's README and F807 with the replayed tables."""
import csv
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

root = Path(__file__).resolve().parents[1]
tables, title = {}, ""
for line in (root / "results/t1171/replay/tables.md").read_text().splitlines():
    if line.startswith("## "):
        title = line[3:]
    elif line.startswith("| ") and not line.startswith(("| Reading", "| ---")):
        tables.setdefault(title, []).append([c.strip() for c in line.split("|")[1:-1]])
parts = {(r[0], r[1], r[2], r[4]): r for r in tables["Word parts"]}
comp = {(r[0], r[1], r[2]): r for r in tables["Composition"]}
match = {(r[0], r[1]): r for r in tables["Matched nonempty cores"]}
rows = []
readme = (root / "results/t715/README.md").read_text().splitlines()
finding = next(r for r in csv.reader(open(root / "findings.csv")) if r and r[0] == "F807")
claim = ",".join(finding)


def number(cell):
    return Decimal(cell.rstrip("%"))


def add(where, what, logged, cell):
    text = logged.replace("−", "-").replace(",", "").rstrip("%")
    want = Decimal(text)
    got = number(cell).quantize(Decimal(1).scaleb(want.as_tuple().exponent), ROUND_HALF_UP)
    rows.append((where, what, logged, cell, "yes" if got == want else "NO"))


def line_of(start):
    return next(i for i, s in enumerate(readme, 1) if s.startswith(start))


names = {"A paragraph end": ("A", "Final"), "A line start": ("A", "First"),
         "B paragraph end": ("B", "Final"), "B line start": ("B", "First")}
for i, s in enumerate(readme, 1):
    cells = [c.strip() for c in s.split("|")[1:-1]]
    at = f"README:{i}"
    if cells and cells[0] in names:
        sec, target = names[cells[0]]
        z = "ZL3b-" + sec
        if cells[-1].startswith(("Core ", "Closing unit ")):
            add(at, f"{z} {target} lines", cells[1], match[z, target][3])
            add(at, f"{z} {target} total", cells[2], parts[z, target, "Main", "Total"][5])
            for part, cell in (("Core", cells[3]), ("Closer", cells[4])):
                for n, k in zip(cell.replace("[", "").replace("]", "").replace(",", " ").split(), (5, 6, 7)):
                    add(at, f"{z} {target} {part} {('excess', 'low', 'high')[k-5]}", n, parts[z, target, "Main", part][k])
            part = "Core" if cells[5].startswith("Core") else "Closer"
            add(at, f"{z} {target} {part} share", cells[5].split()[-1], parts[z, target, "Main", part][8])
            rows.append((at, f"{z} {target} carrying part", part, parts[z, target, "Main", part][9],
                         "yes" if parts[z, target, "Main", part][9] == "yes" else "NO"))
        elif len(cells) == 6 and cells[1].endswith("%"):
            yt, other = comp[z, target, "y/t"], comp[z, target, "Other"]
            for name, logged, cell in (("y/t frequency", cells[1], yt[4]), ("y/t mean", cells[2], yt[7]),
                                       ("other mean", cells[3], other[7]), ("y/t share", cells[4], yt[11]),
                                       ("other share", cells[5], other[11])):
                add(at, f"{z} {target} {name}", logged, cell)
        elif len(cells) == 5:
            r = match[z, target]
            done, total = cells[1].split("/")
            add(at, f"{z} {target} matched", done, r[2])
            add(at, f"{z} {target} all", total, r[3])
            add(at, f"{z} {target} same-line excess", cells[2], r[4])
            for n, k in zip(cells[3].replace("[", "").replace("]", "").replace(",", " ").split(), (5, 6, 7)):
                add(at, f"{z} {target} matched {('excess', 'low', 'high')[k-5]}", n, r[k])
            add(at, f"{z} {target} remaining", cells[4], r[8])
    elif len(cells) == 4 and cells[0] in ("ZL3b", "IT2a", "GC2a"):
        k = cells[0]
        add(at, f"{k} A start closing share", cells[1], parts[k+"-A", "First", "Main", "Closer"][8])
        add(at, f"{k} B start closing share", cells[2], parts[k+"-B", "First", "Main", "Closer"][8])
        add(at, f"{k} B start one-glyph ending", cells[3], parts[k+"-B", "First", "T409", "Closer"][5])

at = f"README:{line_of('classifications and the B opening')}"
gc = parts["GC2a-B", "Final", "Long", "Total"]
for n, k in (("+.016", 5), ("−.139", 6), (".170", 7)):
    add(at, "GC2a-B Final Long total", n, gc[k])

F = "findings.csv F807"
for sec, target, part, logged in (("A", "Final", "Core", "+.43"), ("A", "Final", "Total", "+.73"),
                                  ("B", "Final", "Core", "+.43"), ("B", "Final", "Total", "+.43"),
                                  ("B", "First", "Closer", "+.24"), ("B", "First", "Total", "+.24"),
                                  ("A", "First", "Core", "+.14"), ("A", "First", "Closer", "+.15")):
    add(F, f"ZL3b-{sec} {target} {part}", logged, parts["ZL3b-"+sec, target, "Main", part][5])
add(F, "ZL3b-B start one-glyph ending", "-.02", parts["ZL3b-B", "First", "T409", "Closer"][5])
for sec, target, logged in (("B", "First", "2%"), ("A", "First", "17%"), ("A", "Final", "7%"), ("B", "Final", "1%")):
    add(F, f"ZL3b-{sec} {target} y/t share", logged, comp["ZL3b-"+sec, target, "y/t"][11])
for k, logged in (("ZL3b", "53%"), ("IT2a", "43%"), ("GC2a", "30%")):
    add(F, f"{k}-A start closing share", logged, parts[k+"-A", "First", "Main", "Closer"][8])
for sec, target, logged in (("A", "First", "+.27"), ("B", "First", "+.21"), ("B", "Final", "-.02")):
    add(F, f"ZL3b-{sec} {target} matched excess", logged, match["ZL3b-"+sec, target][5])


def holds(where, what, ok):
    rows.append((where, what, "holds", "holds" if ok else "fails", "yes" if ok else "NO"))


readings = [k + s for k in ("ZL3b-", "IT2a-", "GC2a-") for s in "AB"]
holds("README:3", "paragraph-final core excess above 0, six samples",
      all(Decimal(parts[k, "Final", "Main", "Core"][6]) > 0 for k in readings))
holds("README:4", "B line-start closing unit carries, three readings",
      all(parts[k+"-B", "First", "Main", "Closer"][9] == "yes" for k in ("ZL3b", "IT2a", "GC2a")))
holds(at, "long words only: four ZL classifications unchanged",
      all(parts["ZL3b-"+s, t, "Long", p][9] == parts["ZL3b-"+s, t, "Main", p][9]
          for s, t in names.values() for p in ("Core", "Closer")))
holds(at, "long words only: B opening carried by closing unit, three readings",
      all(parts[k+"-B", "First", "Long", "Closer"][9] == "yes" for k in ("ZL3b", "IT2a", "GC2a")))
holds(F, "matched line-start intervals above 0, six samples",
      all(Decimal(match[k, "First"][6]) > 0 for k in readings))
holds("README matched", "B paragraph-end matched intervals include 0",
      all(Decimal(match[k+"-B", "Final"][6]) <= 0 <= Decimal(match[k+"-B", "Final"][7]) for k in ("ZL3b", "IT2a", "GC2a")))

assert "+.43 of +.73" in claim and "+.43 of +.43" in claim
print(f"# T1171 comparison\n\n{len(rows)} entries, {sum(r[-1] == 'NO' for r in rows)} do not match.\n")
print("| Where | What | Logged | Replayed | Match |\n|---|---|---:|---:|---|")
for r in rows:
    print("| " + " | ".join(r) + " |")
