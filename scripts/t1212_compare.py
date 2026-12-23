"""Compare the T734 replay with every logged number and write the T1212 README."""
import csv
import hashlib
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
old, out = root / "results/t734", root / "results/t1212"
new = out / "replay"
NUMBER = re.compile(r"(?<![A-Za-z_\d.])[-+]?(?:\d+(?:,\d{3})+|\d+)?\.?\d+(?:e[-+]?\d+)?")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def plain(text):
    return text.replace("−", "-")


def tables(path):
    name, head = "", None
    for line in path.read_text().splitlines():
        if line.startswith("## "):
            name, head = line[3:], None
        if line.startswith("|"):
            if not line.strip("|-: "):
                continue
            row = [c.strip() for c in line.split("|")[1:-1]]
            if head is None:
                head = row
            else:
                yield name or "Rows", head, row
        else:
            head = None


def cell_rows(name):
    first, second = list(tables(old / name)), list(tables(new / name))
    if len(first) != len(second):
        raise ValueError(f"{name}: table row counts differ")
    for (table, head, a), (_, _, b) in zip(first, second):
        label = " ".join(a[:2 if name != "panel.md" else 1])
        if table == "T327 controls" and a[0].startswith(("neg", "line")):
            label = " ".join(a[:5])
        for column, x, y in zip(head, a, b, strict=True):
            yield name, table, label, column, x, y, "yes" if x == y else "NO"


cells = [c for name in ("control.md", "tables.md", "panel.md", "archive.md") for c in cell_rows(name)]
with (out / "compare.csv").open("w", newline="") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow("file table row column logged replayed match".split())
    writer.writerows(cells)

# every file the scripts write and T734 committed
logged = [old / n for n in ("archive.md", "control.md", "tables.md", "panel.md", "t734.svg")]
logged += sorted(p for p in (old / "all").rglob("*") if p.is_file())
files, moved = [], []
for a in logged:
    name = str(a.relative_to(old))
    b = new / name
    if not b.is_file():
        files.append((name, "missing", 0, 0, ""))
        continue
    x, y = NUMBER.findall(plain(a.read_text())), NUMBER.findall(plain(b.read_text()))
    differing = sum(p != q for p, q in zip(x, y)) + abs(len(x) - len(y))
    note = "identical" if a.read_bytes() == b.read_bytes() else "differs"
    if note == "differs":
        lines, other = a.read_text().splitlines(), b.read_text().splitlines()
        changed = [(p, q) for p, q in zip(lines, other) if p != q]
        if len(lines) == len(other) and changed and all("GB, macOS" in p and "GB, macOS" in q for p, q in changed):
            note = "differs in the footnote's host line only"
            differing = 0
            x = []
        elif name == "all/t419b/t419b.md" and len(lines) == len(other) and len(changed) == 2:
            for p, q in changed:
                u, v = [c.strip() for c in p.split("|")], [c.strip() for c in q.split("|")]
                if [i for i, (c, d) in enumerate(zip(u, v)) if c != d] != [5]:
                    raise ValueError("t419b differs outside the no-class column")
                moved.append((lines.index(p) + 1, u[1], u[5], v[5], float(u[7])))
            note = "differs in two no-class control cells (hash seed)"
    files.append((name, note, len(x), differing, digest(b)))

replayed = sorted(p for p in new.rglob("*") if p.is_file() and p.name != "texts.sha256")
(new / "texts.sha256").write_text("".join(f"{digest(p)}  {p.relative_to(root)}\n" for p in replayed))


def table_of(path, heading):
    return [row for name, _, row in tables(path) if name == heading]


jack = {(r[0], r[1]): r for r in table_of(new / "tables.md", "Paired jackknife")}
sample = {(r[0], r[1]): r for r in table_of(new / "tables.md", "T369 samples")}
ends = {(r[0], r[1]): r for r in table_of(new / "control.md", "Original ending link")}
rule = {r[0]: r for r in table_of(new / "panel.md", "T646 row rule")}
t327 = {r[0]: r for r in table_of(new / "panel.md", "T327 controls")}
negatives = table_of(new / "panel.md", "T327 controls")[2:]
panel = [r for _, _, r in tables(new / "panel.md") if re.fullmatch(r"\d+[a-l]|L\d", r[0])]
rows = {r[0]: r for r in panel}


def mean(sec, key):
    return float(jack[sec, key][3])


def se(sec, key):
    return float(jack[sec, key][4])


def diff(sec, key):
    return float(jack[sec, key][5])


def paired_se(sec, key):
    return float(jack[sec, key][6])


full = [(float(a), float(z)) for a, z in
        re.findall(r"difference=(\S+) paired_se=\S+ distance=(\S+)", (out / "distance.txt").read_text())]


def dist(sec, key):
    z = next(z for d, z in full if f"{d:+.6f}" == jack[sec, key][5])
    if f"{z:+.4f}" != jack[sec, key][7]:
        raise ValueError("full distance differs from tables.md")
    return z


def zl(sec):
    return float(ends[sec, "ZL"][3])


def label(path):
    row = next(r for _, _, r in tables(path) if r[0] == "ZL")
    return [int(row[1]), float(row[2]), float(row[3]), *map(float, row[4].split("-"))]


latin = next(line for line in (new / "all/t380/t380.md").read_text().splitlines()
             if line.startswith("| Latin, line-final letter written M | all |")).split("|")
latin_z, latin_bar = float(latin[5]), float(latin[6].split("/")[0])
greedy = re.search(r"greedy CI lower > 0 in (\d)/(\d) \(pass\)", (new / "all/t434a/t434a.md").read_text())

finding = next(r for r in csv.reader((root / "findings.csv").open()) if r[0] == "F833")
task = next(r for r in csv.reader((root / "tasks.csv").open()) if r[0] == "T734")
sources = {"README": plain((old / "README.md").read_text()), "F833": plain(" ".join(finding)),
           "T734 row": plain(" ".join(task))}
claims = []


def claim(source, quantity, quoted, values):
    """Each number in the quoted text, rounded as written, must equal the replayed value."""
    if quoted not in sources[source]:
        raise ValueError(f"{source} no longer says {quoted!r}")
    found = NUMBER.findall(quoted.replace(" to ", " ").replace("/", " "))
    if len(found) != len(values):
        raise ValueError(f"{quoted!r} has numbers {found}, expected {len(values)}")
    shown, ok = [], True
    for text, value in zip(found, values):
        digits = len(text.split(".")[1]) if "." in text else 0
        ok &= float(f"{value:.{digits}f}") == float(text.replace(",", ""))
        shown.append(f"{value:.6g}" if isinstance(value, float) else str(value))
    claims.append((source, quantity, quoted, " / ".join(shown), ok))


# F833
claim("F833", "A GC original, A all joined, ZL", ".078 to .050 against ZL's .049",
      [mean("A", "original"), mean("A", "all"), zl("A")])
claim("F833", "A all joined distance and cutoff", "+0.07 paired SE, below the .062 line", [dist("A", "all"), .062])
claim("F833", "A selective", ".063 (+0.99 SE)", [mean("A", "only"), dist("A", "only")])
claim("F833", "B original, all joined, ZL", "B falls from .069 to .048 against ZL's .049",
      [mean("B", "original"), mean("B", "all"), zl("B")])
claim("F833", "Joined rows replicating", "36 of", [int(rule["Joined"][2])])
claim("F833", "Joined testable rows", "40 testable panel rows", [int(rule["Joined"][1])])
claim("F833", "A paired SE, all joined", ".0150 (all joined)", [paired_se("A", "all")])
claim("F833", "A paired SE, selective", ".0140 (selective)", [paired_se("A", "only")])
claim("F833", "A paired SE and distance, original", ".0199 (original, +1.48 SE)",
      [paired_se("A", "original"), dist("A", "original")])
claim("F833", "B distances", "B original +2.08 SE, all joined -0.15 SE", [dist("B", "original"), dist("B", "all")])
j10 = label(new / "all/t409/t409.md")
claim("F833", "10c share and matched interval", ".925 against a matched running-text interval of .928-.966",
      [j10[1], j10[3], j10[4]])

# T734 README
for sec, key, name in [(s, k, n) for s in "AB" for k, n in
                       (("original", "GC original"), ("only", "GC selective"), ("all", "GC all"))]:
    line = next(x for x in sources["README"].splitlines() if x.startswith(f"| {sec} | {name} |"))
    claim("README", f"{sec} {name}: R, SE, GC-ZL, paired SE, distance", line.split(f"{name} | ")[1].rstrip(" |"),
          [mean(sec, key), se(sec, key), diff(sec, key), paired_se(sec, key), dist(sec, key)])
for sec in "AB":
    line = next(x for x in sources["README"].splitlines() if x.startswith(f"| {sec} | ZL |"))
    claim("README", f"{sec} ZL: R, SE", line.split("ZL | ")[1].strip(" |"), [zl(sec), float(ends[sec, "ZL"][6])])
claim("README", "A headline", "from 0.0783 to 0.0500", [mean("A", "original"), mean("A", "all")])
claim("README", "A all joined headline", "below the 0.062 agreement line and 0.074", [.062, dist("A", "all")])
claim("README", "Scored rows", "All 44 scored", [len(panel)])
claim("README", "Joined replicate of testable", "36 of the 40 testable rows",
      [int(rule["Joined"][2]), int(rule["Joined"][1])])
claim("README", "Label closing share", "stays at 0.925", [j10[1]])
t646 = label(root / "results/t646/gc/t409.md")
claim("README", "Labels, original (T646 archive, not rerun)", "936 | 0.925 | 0.932 | 0.909 to 0.952", t646)
claim("README", "Labels, joined", "895 | 0.925 | 0.949 | 0.928 to 0.966", j10)
claim("README", "Latin planted z against bar", "was 6.2, required to fall below 4.0", [latin_z, latin_bar])
claim("README", "A glyphs removed by all joins", "removed 65 readable glyphs",
      [int(sample["A", "original"][5]) - int(sample["A", "all"][5])])
claim("README", "B glyphs removed by all joins", "and 104 in B",
      [int(sample["B", "original"][5]) - int(sample["B", "all"][5])])
claim("T734 row", "Premise: GC2a A and ZL", ".078 against ZL's .049", [mean("A", "original"), zl("A")])

prose = [
    ("Spacing explains 7b (verdict line)", "Exploratory rule in A — spacing explains 7b." in (new / "tables.md").read_text()),
    ("Joined T646 verdict stays in doubt", rule["Joined"][7] == "in doubt"),
    ("Joined: 3 weaker, 4 untestable", rule["Joined"][3] == "3" and rule["Joined"][5] == "4"),
    ("Row 10c now contradicts", rows["10c"][5] == "contradicts"),
    ("Row 7b now replicates", rows["7b"][5] == "replicates"),
    ("Rows 2a, 2b, 4c untestable after their T327 control fails",
     all(rows[k][5] == "not testable" for k in ("2a", "2b", "4c")) and t327["Joined"][7] == "False"),
    ("Four flagged T327 cells, three allowed", t327["Joined"][5] == "4" and len(negatives) == 4),
    ("T327 planted effects recovered in A and B",
     all(float(t327["Joined"][i]) >= 4 for i in (1, 3)) and all(float(t327["Joined"][i]) <= -4 for i in (2, 4))),
    ("Row 4a remains untestable", rows["4a"][5] == "not testable"),
    ("Row 11a becomes testable and replicates", rows["11a"][3] == "not testable" and rows["11a"][5] == "replicates"),
    ("11a passes the five greedy filling controls", bool(greedy) and greedy.groups() == ("5", "5")),
    ("Row 4f gets weaker", rows["4f"][5] == "weaker"),
    ("All retained lines survive", all(sample[s, "all"][3] == sample[s, "original"][3] for s in "AB")),
    ("Selective joins lose no glyph", all(sample[s, "only"][5] == sample[s, "original"][5] for s in "AB")),
    ("Re-parsing creates no new compound glyph", all(r[6] == "0" for r in sample.values())),
]

log = re.findall(r"(\S+) exit=(\d+) seconds=(\d+)", (out / "run.log").read_text())
codes = {name: int(code) for name, code, _ in log}
steps = ("archive", "control", "tables", "rows", "panel", "graph")
mutations = [f"mutate-{m}" for m in ("chain", "mask", "pair", "edge", "archive-control", "panel-archive", "panel-control")]
prose.append(("Each deliberate error exits nonzero", all(codes[m] for m in mutations)))

bad = [c for c in cells if c[-1] != "yes"]
changed = [f for f in files if f[1] in ("missing", "differs")]
slips = [c for c in claims if not c[-1]]
failed = [s for s in steps if codes[s]] + [p for p, ok in prose if not ok]
print("cell differences", len(bad), "changed files", [f[0] for f in changed], "slips", slips, "failed", failed)
if bad or changed or failed or [c[2] for c in slips] != [".0199 (original, +1.48 SE)"]:
    raise ValueError("unexpected difference, read before writing the verdict")

seeds = [(int(a), b, float(c), d) for a, b, c, d in
         re.findall(r"seed=(\d+) layout=(\w) noclass_q3=([\d.]+) pass=(\w+)", (out / "t419b_seeds.txt").read_text())]
if len(moved) != 2 or any(d != "pass" for *_, d in seeds):
    raise ValueError("t419b diagnosis does not hold")
total = sum(f[2] for f in files)
gone = sum(f[3] for f in files)
identical = sum(f[1] == "identical" for f in files)
lines = ["# T1212 · Replay of T734", "",
         f"**Supported.** Every decisive number reproduces. {identical} of {len(files)} files T734 committed are",
         f"byte-identical on replay, and {total - gone:,} of {total:,} numbers in those files are equal.",
         "The replay was full ([plan](plan.md)). Two files are not byte-identical:", "",
         "- the graph, in its footnote's host line only",
         "- `all/t419b/t419b.md`, in two control cells that are not decisive", "",
         "## The two differing cells", "",
         "| Logged and replayed line | Layout | Logged | Replayed | Seeds 0-9 | Must be below |",
         "|---|---|---:|---:|---|---:|"]
for number, layout, a, b, bar in moved:
    seen = [v for _, k, v, _ in seeds if k == layout]
    lines.append(f"| `all/t419b/t419b.md:{number}` | {layout} | {a} | {b} | "
                 f"{min(seen):.2f} to {max(seen):.2f} | {bar:.2f} |")
lines += ["",
          "The column is T419b's no-class plant Q3. `plant_none` (`scripts/t419b_paradigms.py:155`) walks a",
          "set of strings, so the value follows Python's hash seed. The control passes under every seed",
          "tried, and no reading, row or finding changes. Seed 4 reproduces T734's file byte for byte.",
          "T821 saw the same cell move. The reruns are in [t419b_seeds.txt](t419b_seeds.txt).", "",
          "## Text slip", "",
          "Not a replay difference: F833 gives A's original distance as +1.48 SE. The computed value is",
          f"{dist('A', 'original'):+.4f}, so +1.47. T734's README rounds it to +1.475 and F833 rounded that again. It sits",
          "at `findings.csv:834`; the value is at `results/t734/tables.md:18` and at the same line of the",
          "replay. No call rests on it.", "",
         "![Replayed contrasts](replay/t734.svg)", "",
         "## Findings row F833", "",
         "| Source | Quantity | Logged | Replayed | Match |", "|---|---|---|---|---|"]


def claim_lines(wanted):
    return [f"| {s} | {q} | {quoted.replace('|', ',')} | {v} | {'yes' if ok else 'no, text rounding'} |"
            for s, q, quoted, v, ok in claims if s in wanted]


lines += claim_lines(("F833",))
lines += ["", "## T734 README and task row", "",
          "| Source | Quantity | Logged | Replayed | Match |", "|---|---|---|---|---|"]
lines += claim_lines(("README", "T734 row"))
lines += ["", "## Other claims", "", "| Claim | Holds |", "|---|---|"]
lines += [f"| {c} | {'yes' if ok else 'no'} |" for c, ok in prose]
lines += ["", "## Row 7b tables", "",
          "Logged and replayed values are equal in every cell, so each is shown once.", ""]
for name, heading in (("tables.md", "T369 samples"), ("tables.md", "Paired jackknife"),
                      ("control.md", "Original ending link"), ("control.md", "Original paired contrasts")):
    head = next(h for n, h, _ in tables(new / name) if n == heading)
    lines += [f"`{name}`, {heading}:", "", "| " + " | ".join(head) + " |", "|---" * len(head) + "|"]
    lines += ["| " + " | ".join(r) + " |" for r in table_of(new / name, heading)]
    lines.append("")
lines += ["## Panel rows", "",
          "Replayed `panel.md`, equal to the logged one. The Original columns are read from T646's archive.", "",
          "| Row | Original | Call | Joined | Call | Match |", "|---|---|---|---|---|---|"]
lines += [f"| {r[0]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | yes |" for r in panel]
lines += ["", "## Files", "",
          "Every table cell is also in [compare.csv](compare.csv). Hashes of all replayed files are in",
          "[texts.sha256](replay/texts.sha256). `all/t327c/t327c.out` and `all/t383a/t383a.json` are over",
          "100 kB and are not committed.", "",
          "| File | `results/t734/` against `replay/` | Numbers | Differing | Replayed sha256 (16) |",
          "|---|---|---:|---:|---|"]
lines += [f"| {n} | {note} | {count:,} | {d} | {h[:16]} |" if count else f"| {n} | {note} | | {d} | {h[:16]} |"
          for n, note, count, d, h in files]
lines += ["", "## Commands and exit codes", "",
          "`scripts/t1212_run.sh` ran the [planned commands](plan.md). Times are wall seconds.", "",
          "| Step | Exit | Seconds |", "|---|---:|---:|"]
lines += [f"| {s} | {c} | {t} |" for s, c, t in log]
lines += ["", "```sh",
          "scripts/t1212_run.sh setup     # exit 0",
          "scripts/t1212_dl.sh            # exit 0",
          "scripts/t1212_run.sh joined    # with rows, two processes",
          "scripts/t1212_run.sh rows",
          "scripts/t1212_run.sh after",
          "",
          "# diagnosis, exit 0: full-precision distances; its tables equal tables.md and are not kept",
          "cd results/t1212/tree",
          "nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B \\",
          "    ../../../scripts/t1212_distance.py ~/Source/voynich-research \\",
          "    ~/Source/voynich-log/dl/bible-corpus/bibles scripts ../dl > ../distance.md 2> ../distance.txt",
          "cd ../../..",
          "",
          "scripts/t1212_t419b_seeds.sh > results/t1212/t419b_seeds.txt   # diagnosis, exit 0",
          "python3.14 -I -B scripts/t1212_compare.py",
          "```", "",
          "Two path fixes, both for data missing on this machine. No old script was patched, and no",
          "solver was called.", "",
          "- `dl/bible` lacks `Korean.xml`. The first `rows` run exited 1 at t395. The wrapper then passed",
          "  the 108-file `dl/bible-corpus/bibles`, and every job ran again",
          "  ([amendment](plan.md#amendment-bible-folder)).",
          "- `dl/gaskell/gib` is absent. The second `rows` run exited 1 at t402, so the first `after` run",
          "  had incomplete rows. `scripts/t1212_dl.sh` fetched the samples at their recorded hash, and",
          "  the remaining jobs and `after` ran again ([amendment](plan.md#amendment-gibberish-samples)).", "",
          "No T734 finding rests on a drift rho or p."]
(out / "README.md").write_text("\n".join(lines) + "\n")
print(len(cells), "cells,", len(claims), "claims,", len(files), "files,", total, "numbers")
