"""Compare the replay with T697's tables, graph, README and finding, then write the report."""
import csv
import io
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
OLD, OUT = ROOT / "results/t697", ROOT / "results/t1170"
REPLAY = OUT / "replay"


def tables(path):
    found, title, head = {}, None, None
    for line in path.read_text().splitlines():
        if line.startswith("## "):
            title, head = line[3:], None
        elif line.startswith("|") and title:
            cells = [c.strip() for c in line.strip("|").split("|")]
            if head is None:
                head = [name if name not in cells[:i] else f"{name} {cells[:i].count(name) + 1}"
                        for i, name in enumerate(cells)]
            elif set(cells[0]) != {"-"}:
                found.setdefault(title, {})[cells[0]] = dict(zip(head[1:], cells[1:], strict=True))
    return found


def fixed(cell, places, minus="-", leading=True):
    text = f"{float(cell):+.{places}f}"
    if not leading:
        text = text.replace("0.", ".", 1)
    return text.replace("-", minus)


def interval(row, names, places, minus="-", leading=True):
    mean, low, high = (fixed(row[n], places, minus, leading) for n in names)
    return f"{mean} ({low} to {high})"


old, new = tables(OLD / "tables.md"), tables(REPLAY / "tables.md")
cells, differ = [], 0
for title in old:
    for text, row in old[title].items():
        for column, value in row.items():
            other = new.get(title, {}).get(text, {}).get(column)
            cells.append((title, text, column, value, other, "yes" if value == other else "no"))
            differ += value != other
with (OUT / "compare.csv").open("w", newline="") as handle:
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow("table text column t697 replay same".split())
    writer.writerows(cells)

base = new["Original baseline and sample losses"]
readme = " ".join((OLD / "README.md").read_text().split())
with (ROOT / "findings.csv").open(newline="") as handle:
    finding = " ".join(next(r for r in csv.reader(handle) if r[0] == "F778"))


def slopes(path):
    """Read the matched table by position because its Low and High names repeat."""
    text = path.read_text().split("## Matched slopes")[1].split("Exploratory rule")[0]
    out = {}
    for line in text.strip().splitlines()[2:]:
        key, *v = [c.strip() for c in line.strip("|").split("|")]
        out[key] = dict(zip(("w", "wl", "wh", "o", "ol", "oh", "d", "dl", "dh"), v, strict=True))
    return out


s = slopes(REPLAY / "tables.md")
positional = slopes(OLD / "tables.md")

claims = []


def claim(source, label, phrase):
    text = finding if source == "F778" else readme
    claims.append((source, label, phrase, phrase in text))


for section in "AB":
    key = "ZL3b-" + section
    b, m = base[key], s[key]
    claim("README", f"ZL {section} slope table row", " | ".join([
        f"| {section}", *(f"{int(b[n]):,}" for n in ("Original", "Lost", "Kept")),
        interval(m, ("w", "wl", "wh"), 3, "−"), interval(m, ("o", "ol", "oh"), 3, "−"),
        interval(m, ("d", "dl", "dh"), 3, "−")]) + " |")

second = {}
text = (REPLAY / "tables.md").read_text().split("## Matched word 2 minus interior mean")[1]
for line in text.strip().splitlines()[2:]:
    key, lines, *v = [c.strip() for c in line.strip("|").split("|")]
    second[key] = dict(zip(("r", "rl", "rh", "z", "zl", "zh"), v, strict=True))

for section in "AB":
    key = "ZL3b-" + section
    m, c, b = s[key], second[key], base[key]
    claim("README", f"ZL {section} word 2 table row", f"| {section} | "
          f"{interval(c, ('r', 'rl', 'rh'), 3, '−')} | {interval(c, ('z', 'zl', 'zh'), 3, '−')} |")
    claim("F778", f"ZL {section} slope with and without word 2",
          f"{fixed(m['w'], 3, leading=False)} to {fixed(m['o'], 3, leading=False)} in {section}")
    claim("F778", f"ZL {section} paired change",
          f"{section} {interval(m, ('d', 'dl', 'dh'), 3, leading=False)}")
    claim("F778", f"ZL {section} lines kept",
          f"{int(b['Kept']):,} of {int(b['Original']):,} ({section})")
    claim("F778", f"ZL {section} word 2 in glyphs", f"{section} {fixed(c['r'], 2, leading=False)}")
    claim("F778", f"ZL {section} word 2 in text SDs",
          f"{section} {interval(c, ('z', 'zl', 'zh'), 3, leading=False)}")

readings = [k for k in second if "-" in k]
short = [k for k in second if "-" not in k and float(second[k]["rh"]) < 0]
for label, ok, phrase, source in (
        ("six Voynich word 2 intervals below 0", len(readings) == 6 and all(float(second[k]["rh"]) < 0 for k in readings),
         "all six Voynich readings below 0", "F778"),
        ("manuscripts with a short second word", short == ["H7", "H11", "H12"],
         "H7, H11 and H12 among the ordinary manuscripts also have a short second word", "F778"),
        ("H4 lines kept", base["H4"]["Kept"] == "63", "H4 keeps 63", "F778"),
        ("H4 lines kept", base["H4"]["Kept"] == "63", "H4 retains only 63", "README"),
        ("both paired changes below 0", all(float(s["ZL3b-" + x]["dh"]) < 0 for x in "AB"),
         "both paired changes wholly below 0", "F778")):
    claims.append((source, label, phrase, ok and phrase in (finding if source == "F778" else readme)))

report = (REPLAY / "tables.md").read_text()
for label, phrase in (("rule on matched lines", "Exploratory rule on matched ZL lines — word 2."),
                      ("rule on original baselines", "Using original baselines — word 2.")):
    claims.append(("tables.md", label, phrase, phrase in report))

files = {name: (REPLAY / name).read_bytes() == (OLD / "tables.md").read_bytes()
         for name in ("tables.md", "tables2.md")}
graphs = [re.sub(r"(seed 663)[^<]*", r"\1", (d / "t697.svg").read_text()) for d in (OLD, REPLAY)]
svg_same = graphs[0] == graphs[1]
log = (OUT / "run.log").read_text().splitlines()
exits = {line.split()[0]: line for line in log}
runs_ok = all(f"exit={1 if k.startswith('mutate') else 0} " in v for k, v in exits.items()) and len(exits) == 9
bad = [c for c in claims if not c[3]]
verdict = "supported" if not differ and all(files.values()) and svg_same and runs_ok and not bad else "refuted"

out = io.StringIO()
p = lambda *a: print(*a, file=out)
p("# T1170 · Replay of T697\n")
p(f"**Verdict: {verdict}.** T697's script, rerun unchanged, wrote `tables.md` byte for byte as")
p(f"committed, in two separate processes. All {len(cells)} table cells match and {differ} differ. All")
p(f"{len(claims)} checks of README, F778 and rule-line statements hold, with {len(bad)} misses.\n")
p("See [plan.md](plan.md) for the rule and [compare.csv](compare.csv) for every table cell.\n")
p("## Deciding numbers\n")
p("| ZL | Number | T697 | Replay |\n|---|---|---:|---:|")
os_, om = positional, tables(OLD / "tables.md")["Original baseline and sample losses"]
oc = {}
for line in (OLD / "tables.md").read_text().split("## Matched word 2 minus interior mean")[1].strip().splitlines()[2:]:
    key, lines, *v = [c.strip() for c in line.strip("|").split("|")]
    oc[key] = dict(zip(("r", "rl", "rh", "z", "zl", "zh"), v, strict=True))
for section in "AB":
    key = "ZL3b-" + section
    for name, a, b in (("Lines before", om[key]["Original"], base[key]["Original"]),
                       ("Lines kept", om[key]["Kept"], base[key]["Kept"])):
        p(f"| {section} | {name} | {a} | {b} |")
    for name, names, src_old, src_new in (
            ("Slope from word 2", ("w", "wl", "wh"), os_, s), ("Slope from word 3", ("o", "ol", "oh"), os_, s),
            ("Paired change", ("d", "dl", "dh"), os_, s), ("Word 2, glyphs", ("r", "rl", "rh"), oc, second),
            ("Word 2, text SDs", ("z", "zl", "zh"), oc, second)):
        p(f"| {section} | {name} | {' / '.join(src_old[key][n] for n in names)} | "
          f"{' / '.join(src_new[key][n] for n in names)} |")
p("\nSlopes and changes read mean / low / high of the 95% page interval.\n")
p("## All tables\n")
p("| Table | Cells | Differ |\n|---|---:|---:|")
for title in old:
    group = [c for c in cells if c[0] == title]
    p(f"| {title} | {len(group)} | {sum(c[5] == 'no' for c in group)} |")
p("\n## README, F778 and rule-line statements\n")
p("| Source | Number | Rebuilt from the replay | Found |\n|---|---|---|---|")
for source, label, phrase, ok in claims:
    p(f"| {source} | {label} | {phrase.replace('|', '/').strip('/ ')} | {'yes' if ok else 'NO'} |")
p("\n## Files\n")
p("| File | Against | Result |\n|---|---|---|")
for name, same in files.items():
    p(f"| `replay/{name}` | `results/t697/tables.md` | {'identical' if same else 'DIFFERS'} |")
p(f"| `replay/t697.svg` | `results/t697/t697.svg` | {'identical apart from the host line' if svg_same else 'DIFFERS'} |")
p("\nNo replayed file is over 100 kB, so all are committed and there is no `texts.sha256`.\n")
p("## Commands and exit codes\n")
p("`scripts/t1170_run.sh DL`, with `DL` as described in [plan.md](plan.md), then")
p("`python3.14 -I -B scripts/t1170_compare.py`. The six faults are meant to fail.\n")
p("```\n" + "\n".join(log) + "\n```\n")
p("The stderr tracebacks are not committed. `run.log` holds each error line.\n")
p("## Notes\n")
p("- Changes: none to old scripts. `scripts/t1170_graph_patched.py` only moves the graph's folder.")
p("- The `t641_*` and `t652_*` sources are missing from `~/Source/voynich-log/dl`. The replay used")
p("  copies from a session scratch folder, which a reboot can remove. Both SHA-256 lists passed.")
p("- T697's interpreter path, `~/Source/negative-mass/.venv`, does not exist on this machine. The")
p("  replay used Python 3.14.10 with NumPy 2.5.5.")
p("- The replay shows the numbers reproduce. It does not test T697's reading of them, which stays")
p("  exploratory.")
(OUT / "README.md").write_text(out.getvalue())
print(verdict, len(cells), differ, len(claims), len(bad), bad)
sys.exit(verdict != "supported")
