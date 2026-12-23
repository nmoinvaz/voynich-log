"""Compare the T728 replay with every logged number and write the T1173 README."""
import csv
import hashlib
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
old, new = root / "results/t728", root / "results/t1173/replay"
out = root / "results/t1173"


def tables(path):
    name, head = "", None
    for line in path.read_text().splitlines():
        if line.startswith("## "):
            name, head = line[3:], None
        elif line.startswith("| ") and "---" not in line:
            cells = [c.strip() for c in line.split("|")[1:-1]]
            if head is None:
                head = cells
            else:
                yield name, head, cells
        elif not line.startswith("|"):
            head = None


cells = []
for file in ("control.md", "tables.md"):
    first, second = list(tables(old / file)), list(tables(new / file))
    if len(first) != len(second):
        raise ValueError("table row counts differ")
    for (name, head, a), (_, _, b) in zip(first, second):
        label = " ".join(a[:3] if name == "Word inventory" else a[:2])
        for column, x, y in zip(head, a, b, strict=True):
            cells.append((file, name, label, column, x, y, "yes" if x == y else "NO"))
with (out / "compare.csv").open("w", newline="") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow("file table row column logged replayed match".split())
    writer.writerows(cells)

full = {(name, a[0], a[1]): a for name, _, a in tables(new / "unrounded.md")}
rows = list(tables(new / "tables.md"))
pick = {(name, a[0], a[1]): a for name, _, a in rows}
contrast = [list(map(float, line.split()[1:]))
            for line in (new / "unrounded-contrast.txt").read_text().splitlines()][1:]
contrast = dict(zip("BA", contrast))


def ending(sec, edit, i):
    return float(full["Ending contrasts", sec, edit][2+i])


def gaps(sec, sample):
    row = pick["GC separators", sec, sample]
    return int(row[2]), int(row[5])


def share(sec, sample):
    commas, eligible = gaps(sec, sample)
    return 100*commas/eligible


def plain(text):
    return text.replace("−", "-")


finding = next(r for r in csv.reader((root / "findings.csv").open()) if r[0] == "F819")
task = next(r for r in csv.reader((root / "tasks.csv").open()) if r[0] == "T728")
sources = {"README": plain((old / "README.md").read_text()), "F819": plain(" ".join(finding)),
           "T728 row": plain(" ".join(task))}
claims = []


def claim(source, quantity, quoted, values):
    """Each number in the quoted text, rounded as written, must equal the replayed value."""
    if quoted not in sources[source]:
        raise ValueError(f"{source} no longer says {quoted!r}")
    found = re.findall(r"[+-]?(?:\d[\d,]*)?\.?\d+", quoted.replace(" to ", " "))
    if len(found) != len(values):
        raise ValueError(f"{quoted!r} has {len(found)} numbers, expected {len(values)}")
    shown, ok = [], True
    for text, value in zip(found, values):
        digits = len(text.split(".")[1]) if "." in text else 0
        got = f"{value:.{digits}f}"
        ok &= float(got) == float(text.replace(",", ""))
        shown.append(f"{value:.{digits+2}f}" if isinstance(value, float) else str(value))
    claims.append((source, quantity, quoted, " / ".join(shown), "yes" if ok else "no"))


def triple(sec, edit, first=0):
    return [ending(sec, edit, first+i) for i in range(3)]


points = {s: [100*x for x in contrast[s]] for s in "BA"}
claim("README", "B contrast, prose", "14.15 percentage points", points["B"][:1])
for sec, three, two, everything, diff in (
        ("B", "115/130 (88.46%)", "515/693 (74.31%)", "820/6,923 (11.84%)", "+14.15 (+7.05 to +21.32)"),
        ("A", "16/20 (80.00%)", "143/192 (74.48%)", "258/2,395 (10.77%)", "+5.52 (-27.08 to +29.21)")):
    for quoted, sample, name in ((three, "thirds", "1:3"), (two, "splits", "1:2"), (everything, "all", "all")):
        claim("README", f"{sec} {name} gaps", quoted, [*gaps(sec, sample), share(sec, sample)])
    claim("README", f"{sec} 1:3 minus 1:2, points", diff, points[sec])
claim("README", "B paired change, thirds", "-0.0131 (-0.0213 to -0.0056)", triple("B", "thirds", 3))
for edit, b, a in (("none", "+0.0169 (+0.0084 to +0.0282)", "-0.0072 (-0.0357 to +0.0281)"),
                   ("thirds", "+0.0038 (-0.0006 to +0.0107)", "-0.0161 (-0.0443 to +0.0179)"),
                   ("remaining", "+0.0160 (+0.0080 to +0.0255)", "-0.0032 (-0.0312 to +0.0337)")):
    claim("README", f"B GC-ZL, restored {edit}", b, triple("B", edit))
    claim("README", f"A GC-ZL, restored {edit}", a, triple("A", edit))
it = {a[0]: a for name, _, a in rows if name == "IT on the same occurrences"}
for sec, quoted in (("B", "| B | 1 | 18 | 36 | 2 | 8 | 0 |"), ("A", "| A | 0 | 0 | 6 | 0 | 4 | 0 |")):
    claim("README", f"{sec} IT classes", quoted, [int(x) for x in it[sec][2:]])

claim("F819", "B 1:3 share", "88%", [share("B", "thirds")])
claim("F819", "B 1:2 share", "74%", [share("B", "splits")])
claim("F819", "B all-space share", "12%", [share("B", "all")])
claim("F819", "B contrast point", "+14.2 points", points["B"][:1])
claim("F819", "B contrast interval", "+7.1 to +21.3", points["B"][1:])
claim("F819", "B GC-ZL, thirds restored", "+.004 (-.001 to +.011)", triple("B", "thirds"))
claim("F819", "B 1:3 and 1:2 counts", "B 115/130 against 515/693", [*gaps("B", "thirds"), *gaps("B", "splits")])
claim("F819", "B all gaps", "820/6,923", [*gaps("B", "all")])
claim("F819", "A 1:3 and 1:2 counts", "A 16/20 against 143/192", [*gaps("A", "thirds"), *gaps("A", "splits")])
claim("F819", "A contrast, points", "+5.5, -27.1 to +29.2", points["A"])
claim("F819", "B paired change", "-.013 (-.021 to -.006)", triple("B", "thirds", 3))
claim("F819", "B other complex alone", "+.016", [ending("B", "remaining", 0)])
control = {a[0]: a for name, _, a in tables(new / "control.md")}
thirds, rest = int(control["B"][2]), int(control["B"][3])
claim("T728 row", "B 1:3 of complex spans", "65 of 68", [thirds, thirds+rest])

inventory = [a for name, _, a in rows if name == "Word inventory"]
matching = [(a[0], a[3]) for a in inventory if int(a[5])]
breaks = {a[4] for name, _, a in rows if name == "GC separators"}
empty = {a[2] for name, _, a in rows if name == "Uncertainty contrasts"}
log = dict(re.findall(r"(\S+) exit=(\d+)", (out / "run.log").read_text()))
same = lambda a, b: a.read_bytes() == b.read_bytes()
prose = [
    ("Weak cuts: B contrast interval above zero", contrast["B"][1] > 0),
    ("A interval includes zero", contrast["A"][1] <= 0 <= contrast["A"][2]),
    ("Other complex divisions alone leave B positive", ending("B", "remaining", 1) > 0),
    ("Every 1:3 ZL word type occurs once", {a[2] for a in inventory} == {"1"}),
    ("Only matching IT division is chey·qy·taiin in B", matching == [("B", "chey·qy·taiin")]),
    ("IT2a matches GC's three-way division once in B (F819)", it["B"][2] == "1"),
    ("No drawing breaks among the GC separators", breaks == {"0"}),
    ("Every draw had both denominators", empty == {"0"}),
    ("GC paragraph commas 2242", "GC paragraph commas 2242." in (new / "control.md").read_text()),
    ("A fresh process reproduces tables and controls",
     same(new / "tables.md", new / "tables-again.md") and same(new / "control.md", new / "control-again.md")),
    ("Each deliberate error exits nonzero",
     all(log[f"mutate-{m}"] != "0" for m in ("edit", "comma", "it", "page", "edge"))),
]

files = []
for name in ("control.md", "tables.md", "t728.svg"):
    a, b = (old / name).read_bytes(), (new / name).read_bytes()
    note = "identical" if a == b else "differs"
    if a != b:
        x, y = a.splitlines(), b.splitlines()
        changed = [(p, q) for p, q in zip(x, y) if p != q]
        if len(x) == len(y) and len(changed) == 1 and all(b"GB, macOS" in line for line in changed[0]):
            note = "differs in the footnote's host line only"
    files.append((name, note, hashlib.sha256(a).hexdigest()[:16], hashlib.sha256(b).hexdigest()[:16]))

hashed = sorted(p for p in new.iterdir() if p.is_file())
(new / "texts.sha256").unlink(missing_ok=True)
(new / "texts.sha256").write_text("".join(
    f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root)}\n"
    for p in hashed if p.name != "texts.sha256"))

bad = [c for c in cells if c[-1] != "yes"]
slips = [c for c in claims if c[-1] != "yes"]
if bad or not all(ok for _, ok in prose) or [c[2] for c in slips] != ["+14.2 points", "+7.1 to +21.3"]:
    raise ValueError(f"unexpected difference: {bad} {slips} {prose}")

lines = ["# T1173 · Replay of T728", "",
         "**Supported.** T728's `control.md` and `tables.md` are byte-identical on replay, so every",
         f"logged estimate reproduces ({len(cells)} table cells, [compare.csv](compare.csv)).",
         "The replay was full ([plan](plan.md)).", "",
         "F819's text rounds two B figures wrongly, each from T728's already rounded README:", "",
         "| F819 says | Replayed | Correct one-decimal figure | T728 README |", "|---|---|---|---|",
         f"| +14.2 points | {points['B'][0]:.4f} | +14.1 | +14.15 |",
         f"| +7.1 to +21.3 | {points['B'][1]:.4f} to {points['B'][2]:.4f} | +7.0 to +21.3 | +7.05 to +21.32 |", "",
         "The interval stays above zero, so the weak-cuts decision does not change. The F819 text is at",
         "`findings.csv:820`. The replayed values are at `replay/tables.md:31`, the same line as",
         "`results/t728/tables.md:31`. The other numbers in T728's plan and README (seeds, draws, percentiles,",
         "the f34r.5 gap) are settings of the unchanged code.", "",
         "![Replayed intervals](replay/t728.svg)", "",
         "## Files", "",
         "| File | `results/t728/` against `replay/` | Logged sha256 (16) | Replayed sha256 (16) |",
         "|---|---|---|---|"]
lines += [f"| {n} | {note} | {a} | {b} |" for n, note, a, b in files]
lines += ["", "## Quoted numbers", "",
          "Replayed values show two more digits than the quoted text.", "",
          "| Source | Quantity | Logged | Replayed | Match |", "|---|---|---|---|---|"]
lines += [f"| {s} | {q} | {quoted.strip('| ').replace(' | ', ', ')} | {v} | "
          f"{'yes' if m == 'yes' else 'no, text rounding'} |" for s, q, quoted, v, m in claims]
lines += ["", "## Other claims", "", "| Claim | Holds |", "|---|---|"]
lines += [f"| {c} | {'yes' if ok else 'no'} |" for c, ok in prose]
lines += ["", "## Table cells", "", "| File | Table | Cells | Differing |", "|---|---|---:|---:|"]
for key in dict.fromkeys((c[0], c[1]) for c in cells):
    group = [c for c in cells if c[:2] == key]
    lines.append(f"| {key[0]} | {key[1]} | {len(group)} | {sum(c[-1] != 'yes' for c in group)} |")
lines += ["", "## Commands and exit codes", "",
          "`scripts/t1173_run.sh` ran the [planned commands](plan.md). Times are wall seconds.", "",
          "| Step | Exit | Seconds |", "|---|---:|---:|"]
lines += [f"| {s} | {c} | {t} |" for s, c, t in re.findall(r"(\S+) exit=(\d+) seconds=(\d+)", (out / "run.log").read_text())]
lines += ["", "Then, with the same interpreter, arguments and `nice -n 10`:", "",
          "```sh",
          "python -I -B scripts/t1173_unrounded.py $A > replay/unrounded.md 2> replay/unrounded-contrast.txt  # exit 0",
          "python3.14 -I -B scripts/t1173_compare.py                                                          # exit 0",
          "```", "",
          "`t1173_unrounded.py` was added after the plan. It prints the same report at full precision,",
          "to settle the roundings. `t1173_graph.py` is the only patched copy: its folder is",
          "`results/t1173/replay`. No old script was changed, and no solver was called.", "",
          "The import chain loads `t156_161.py`. T728 reports no drift rho or p."]
(out / "README.md").write_text("\n".join(lines) + "\n")
print(len(cells), "cells,", len(claims), "claims,", len(slips), "rounding slips")
