"""T1175. Compare the replay with T735's files and finding F830, and write README.md.
Usage: t1175_compare.py (from the repo root)"""
import csv
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

D = Path("results/t1175")
R = D / "replay"
OLD = Path("results/t735")


def tables(path):
    """Every cell of every md table, keyed by section, row label and column."""
    out, lines, section, head = {}, {}, "", None
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if line.startswith("## "):
            section, head = line[3:], None
        if not line.startswith("|"):
            head = None
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if head is None:
            head = cells
        elif set(cells[0]) - set("-:"):
            keys = [c for h, c in zip(head, cells) if h in ("Group", "Reading", "Position")]
            for h, c in zip(head, cells):
                if h not in ("Group", "Reading", "Position"):
                    out[section, " ".join(keys), h] = c
                    lines[section, " ".join(keys), h] = number
    return out, lines


old, old_lines = tables(OLD / "tables.md")
new, _ = tables(R / "tables.md")
assert old.keys() == new.keys() and len(old) == 2*7 + 12*12 + 6*14 + 48*11
rows = [("tables.md", f"{s}, {k}: {h}", v, new[s, k, h], v == new[s, k, h]) for (s, k, h), v in old.items()]


def fmt(x, like):
    """Round x once, half up, to the places and leading-zero style of like."""
    places = len(like.partition(".")[2])
    s = str(Decimal(x).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP))
    return s.removeprefix("0") if like.startswith(".") else s


def compare(source, item, printed, value):
    got = fmt(value, printed)
    rows.append((source, item, printed, got, got == printed))


def cluster(group, reader, col): return new["Repeated marks", f"{group} {reader}", col]
def same(group, col): return new["Same line", group, col]
def position(reader, pos, col): return new["Position", f"All {reader} {pos}", col]
def pct(x): return str(Decimal(x)*100)


NUM = r"(\d*\.\d+|\d[\d,]*)"
POSITIONS = {"First": "First", "Middle": "Middle", "Final": "Final", "ZL drawing break": "Drawing"}

# old README tables, each value rounded once from the replay
seen = 0
for line in (OLD / "README.md").read_text().splitlines():
    c = [x.strip() for x in line.strip("|").split("|")]
    if c[0] in ("All", "A", "B") and len(c) == 5:
        g, reader = c[0], c[1]
        printed = re.findall(NUM, " ".join(c[2:]))
        cols = ["At-least-two", "Mean", "Ratio", "Low", "High"]
        for col, p in zip(cols, printed, strict=True):
            compare("README.md", f"{g} {reader}: {col}", p, cluster(g, reader, col))
    elif c[0] in ("All", "A", "B") and len(c) == 7:
        g = c[0]
        printed = re.findall(NUM, " ".join(c[1:]))
        values = [same(g, "Lines"), same(g, "Both"), same(g, "Expected-both"), pct(same(g, "GC-if-ZL")),
                  pct(same(g, "GC-if-plain")), same(g, "MH"), same(g, "Low"), same(g, "High")]
        cols = ["Lines", "Both", "Expected-both", "GC-if-ZL %", "GC-if-plain %", "MH", "Low", "High"]
        for col, p, v in zip(cols, printed, values, strict=True):
            compare("README.md", f"{g} same line: {col}", p.replace(",", ""), v)
    elif c[0] in POSITIONS:
        pos = POSITIONS[c[0]]
        printed = re.findall(NUM, " ".join(c[1:]))
        values = [x for r in ("ZL", "GC") for x in
                  (pct(position(r, pos, "Rate")), *(position(r, pos, h) for h in ("MH", "Low", "High")))]
        cols = [f"{r} {h}" for r in ("ZL", "GC") for h in ("marked %", "MH", "Low", "High")]
        for col, p, v in zip(cols, printed, values, strict=True):
            compare("README.md", f"{c[0]}: {col}", p, v)
    else:
        continue
    seen += 1
assert seen == 13
compare("README.md", "prose: lines marked in both", "821", same("All", "Both"))
compare("README.md", "prose: expected from page rates", "642", same("All", "Expected-both"))
compare("README.md", "prose: ZL overall share %", "41.04", pct(position("ZL", "First", "Overall")))
compare("README.md", "prose: GC overall share %", "35.37", pct(position("GC", "First", "Overall")))

# every number in the F830 row
f830 = next(r for r in csv.reader(open("findings.csv")) if r[0] == "F830")
text = " | ".join(f830)
F830 = [
    (r"ZL (524) against (497\.1), ratio (1\.054), interval (1\.009)-(1\.102); GC2a (1\.158), (1\.090)-(1\.240)",
     [*(cluster("All", "ZL", h) for h in ("At-least-two", "Mean", "Ratio", "Low", "High")),
      *(cluster("All", "GC", h) for h in ("Ratio", "Low", "High"))]),
    (r"(821) against (642), page-stratified odds ratio (2\.52), (2\.17)-(2\.94)",
     [same("All", h) for h in ("Both", "Expected-both", "MH", "Low", "High")]),
    (r"A: ZL (1\.129), GC (1\.411); B: ZL (1\.020) \((\.970)-(1\.074)\), GC (1\.084); "
     r"agreement odds ratio A (2\.94), B (2\.32)",
     [cluster("A", "ZL", "Ratio"), cluster("A", "GC", "Ratio"),
      *(cluster("B", "ZL", h) for h in ("Ratio", "Low", "High")), cluster("B", "GC", "Ratio"),
      same("A", "MH"), same("B", "MH")]),
    (r"first ZL (1\.13) \(GC (\.89)\), middle (1\.31) \((1\.46)\), final (\.59) \((\.66)\), "
     r"drawing break (\.98) \((1\.29)\)",
     [position(r, p, "MH") for p in POSITIONS.values() for r in ("ZL", "GC")]),
]
for pattern, values in F830:
    found = re.search(pattern, text)
    assert found, pattern
    for i, (printed, value) in enumerate(zip(found.groups(), values, strict=True)):
        compare("F830", f"{found[0][:28]}… #{i + 1}", printed, value)

# control text and graph
for a, b in zip((OLD / "control.txt").read_text().splitlines(),
                (R / "control.txt").read_text().splitlines(), strict=True):
    rows.append(("control.txt", "line", a, b, a == b))
svg_old, svg_new = ((p / "t735.svg").read_text().splitlines() for p in (OLD, R))
assert len(svg_old) == len(svg_new)
svg_diff = [(a, b) for a, b in zip(svg_old, svg_new) if a != b]
assert len(svg_diff) == 1 and "seed 735" in svg_diff[0][0]
titles = [re.findall(r"<title>(.*?)</title>", "\n".join(s)) for s in (svg_old, svg_new)]
for a, b in zip(*titles, strict=True):
    rows.append(("t735.svg", "marker", a, b, a == b))

same_files = {f: (OLD / f).read_bytes() == (R / f).read_bytes() for f in ("control.txt", "tables.md", "t735.svg")}
log = dict(line.split(" ", 1) for line in (D / "run.log").read_text().splitlines())
checks = {"exchange": "exact expectation", "page": "page weights", "odds": "known MH", "edge": "decision boundaries"}
claims = [
    ("control and score exit 0, so the T680 inventory, exchange-mean and T680 odds checks pass",
     all(log[k].startswith("exit=0") for k in ("control", "score", "graph"))),
    *((f"`--mutate={m}` stops at the `{c}` check",
       log[f"mutate-{m}"].startswith("exit=1")
       and (R / f"mutate-{m}.txt").read_text().rstrip().endswith(f"ValueError: {c}")) for m, c in checks.items()),
    ("Pooled decision is line-level", "Pooled decision — line-level." in (R / "tables.md").read_text()),
    ("Section B alone of All, A and B has a ZL interval spanning one",
     [g for g in ("All", "A", "B") if float(cluster(g, "ZL", "Low")) <= 1] == ["B"]),
    ("Agreement odds ratio is above one in every section and hand",
     all(float(same(g, "Low")) > 1 for g in ("All", "A", "B", "H1", "H2", "H3"))),
    ("Pooled drawing-break intervals include one",
     all(float(position(r, "Drawing", "Low")) <= 1 <= float(position(r, "Drawing", "High")) for r in ("ZL", "GC"))),
    ("Lower odds at paragraph ends and higher in the middle, both readings",
     all(float(position(r, "Final", "High")) < 1 < float(position(r, "Middle", "Low")) for r in ("ZL", "GC"))),
]
assert all(ok for _, ok in claims), claims

bad = [r for r in rows if not r[4]]
# only F830's own rounding may differ: the computed tables are compared byte for byte
assert all(r[0] == "F830" for r in bad) and same_files["control.txt"] and same_files["tables.md"]
assert [(r[2], r[3]) for r in bad] == [("2.52", "2.51"), ("2.17", "2.16"), (".89", ".88")], bad
source = {"2.52": "MH", "2.17": "Low", ".89": "MH"}
where = {"2.52": "All", "2.17": "All", ".89": "All GC First"}
slips = []
for _, _, printed, got, _ in bad:
    key = ("Position" if printed == ".89" else "Same line", where[printed], source[printed])
    slips.append(f"| `{printed}` | `{new[key]}` | {got} | `{OLD}/tables.md:{old_lines[key]}` |")
f830_line = next(i for i, line in enumerate(open("findings.csv"), 1) if line.startswith("F830,"))

exits = [f"| {k} | {v.split()[0][5:]} | {v.split()[1][8:]} |" for k, v in log.items()]
counts = [f"| {s} | {sum(r[4] for r in rows if r[0] == s)} of {sum(r[0] == s for r in rows)} |"
          for s in dict.fromkeys(r[0] for r in rows)]
out = f"""# T1175 · Does T735 reproduce on a replay of its own scripts?

**Supported.** The replayed `tables.md` and `control.txt` are byte-identical to T735's.
The graph differs only in the footnote's host line.
F830 prints three numbers .01 too high. These are rounding slips in the ledger row,
not differences between runs. None changes the line-level decision.

This replay says nothing about why doubtful spaces gather on lines.

![Repeated marks in the replay](replay/t735.svg)

## F830 rounding

The old README rounded to three places, and F830 rounded those again.
All three are on `findings.csv:{f830_line}`.

| F830 prints | Computed | Rounded once | Computed value at |
|---|---:|---:|---|
{chr(10).join(slips)}

## Values matching

| Source | Matching |
|---|---:|
{chr(10).join(counts)}

## Commands

See [plan.md](plan.md). `scripts/t1175_run.sh` ran T735's commands, one process at
`nice -n 10`, with Python 3.14.10, numpy 2.5.5 and `-I -B`. The old scripts ran
unchanged. `scripts/t1175_graph.py` is a sed copy of `t735_graph.py` that writes into
`results/t1175/replay`. The solver was not called. No replayed file exceeds 100 kB, so
all are committed and there is no `texts.sha256`.

```sh
scripts/t1175_run.sh
python3.14 -I -B scripts/t1175_compare.py
```

| Run | Exit | Seconds |
|---|---:|---:|
{chr(10).join(exits)}

The four `mutate` runs are deliberate faults and should exit 1.

## Checks and prose claims

| Claim | Holds |
|---|---|
{chr(10).join(f"| {c} | {'yes' if ok else 'NO'} |" for c, ok in claims)}

## Every compared number

In the README.md and F830 rows, the Replay column is rounded once to the printed places.

| Source | Item | T735 | Replay | Match |
|---|---|---|---|---|
{chr(10).join(f"| {s} | {i} | {a} | {b} | {'yes' if ok else 'NO'} |" for s, i, a, b, ok in rows)}
"""
(D / "README.md").write_text(out)
print(same_files, len(rows), sum(r[4] for r in rows))
print("\n".join(counts))
