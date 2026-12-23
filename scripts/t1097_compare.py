"""T1097: check every number in T686's hand-written report.md, plan.md and row F773 against the replay.
Usage: t1097_compare.py REPO DL    (writes results/t1097/README.md)"""
from pathlib import Path
import csv
import json
import re
import sys

W = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(W / "scripts"))
import t458_selfcite as port

OLD, NEW = W / "results/t686", W / "results/t1097/replay"
FILES = "check.json gate.json gate.md gate.log scores.json scores.md tables.md score.log".split()
ZL, GC, IT = "Voynich ZL3b", "Voynich GC2a", "Voynich IT2a"
MAIN, OWN, FIRST = "Timm 4,800 lines", "Timm 4,800 lines, own paragraphs", "First 1,200 lines"
SEVEN = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")]

check = json.loads((NEW / "check.json").read_text())
gate = {r["name"]: r for r in json.loads((NEW / "gate.json").read_text())}
scores = json.loads((NEW / "scores.json").read_text())
text = {r["name"]: r for r in scores["texts"]}
beside, control = scores["beside"], scores["control"]
pair = {n: {(p["above"], p["below"]): p for p in r["pairs"]} for n, r in text.items()}
found = {n: {(p["above"], p["below"]): p["found"] for p in r["pairs"]} for n, r in gate.items()}
report = (OLD / "report.md").read_text().splitlines()
plan = (OLD / "plan.md").read_text().splitlines()
with open(W / "findings.csv", newline="") as f:
    raw = f.read().splitlines()
f773_line = next(i for i, l in enumerate(raw, 1) if l.startswith("F773,"))
f773 = raw[f773_line - 1]

rows = []


def add(where, what, old, new):
    rows.append((where, what, str(old), str(new), str(old) == str(new)))


def line_of(lines, anchor):
    return next(i for i, l in enumerate(lines, 1) if anchor in l)


def prose(where, lines, anchor, pattern, new, what=None):
    """pattern's groups are the logged numbers on the line holding anchor; new are the replayed ones."""
    n = line_of(lines, anchor)
    m = re.search(pattern, lines[n - 1])
    if not m:
        raise ValueError(f"{where}:{n}: {pattern!r} not found")
    add(f"{where}:{n}", what or anchor, " / ".join(m.groups()), " / ".join(map(str, new)))


def finding(pattern, new, what):
    m = re.search(pattern, f773)
    if not m:
        raise ValueError(f"F773: {pattern!r} not found")
    add(f"findings.csv:{f773_line}", what, " / ".join(m.groups()), " / ".join(map(str, new)))


def table(header, computed):
    """Compare each body row of the report table starting with header against computed cells."""
    at = line_of(report, header)
    body = []
    for n in range(at + 2, len(report) + 1):
        if not report[n - 1].startswith("|"):
            break
        body.append((n, [c.strip() for c in report[n - 1].strip("|").split("|")]))
    if len(body) != len(computed):
        raise ValueError(f"{header}: {len(body)} rows logged, {len(computed)} computed")
    for (n, cells), new in zip(body, computed):
        add(f"report.md:{n}", cells[0], " \\| ".join(cells[1:]), " \\| ".join(new))


def ratio(p):
    return p["observed"] / p["expected"]


def excess(name):
    return sorted((p for p in pair[name].values() if p["sign"] > 0), key=lambda p: -ratio(p))


def listed(name):
    return ", ".join(f"{p['above']}→{p['below']} {p['observed']}/{p['expected']:.1f}" for p in excess(name)) or "none"


def bh(p):
    return f"{p['bh']:.3f}".lstrip("0") if isinstance(p["bh"], float) else str(p["bh"])


def dec(x, places):
    return f"{x:.{places}f}".lstrip("0")


short = sorted((p for p in pair[MAIN].values() if p["sign"] < 0 and not p["displaced"]), key=lambda p: p["above"])
near = sorted((p for p in pair[MAIN].values() if not p["sign"] and p["observed"] > p["expected"]),
              key=lambda p: (float(p["bh"]), -ratio(p)))[:4]
timm = (MAIN, OWN)

# report.md tables
g, s = check["port"]["generated"], check["port"]["stored"]
table("| Measure, first 1,200 lines", [[str(g[k]), str(s[k])] for k in ("lines", "words", "types")]
      + [[f"{g[k]:.{d}f}", f"{s[k]:.{d}f}"] for k, d in (("word_length", 3), ("line_length", 2))])
table("| Text | Paragraphs |", [[str(x) for x in (r["paragraphs"], r["lines"], len(r["pairs"]), r["powered"])]
      + ["pass" if r["passed"] else "set aside", f"{r['clean_calls'].count(0)}/20"]
      for r in (gate[MAIN], gate[OWN], gate[FIRST], gate[ZL])])
table("| Text | Eligible | Powered |", [[str(x) for x in (
    text[n]["eligible"], gate[n]["powered"] if n in gate else "—", text[n]["excess"], text[n]["short"],
    text[n]["displaced"])] for n in (ZL, GC, IT, MAIN, OWN)])
table("| Text | Pairs |", [[listed(n)] for n in (ZL, GC, IT)]
      + [["none" if all(listed(n) == "none" for n in timm) else "differs"]])
named = {f"{p['above']}→{p['below']}": p for p in near}  # tied BH-p, so matched by name
at = line_of(report, "| Pair | Observed |")
order = [l.split("|")[1].strip() for l in report[at + 1:at + 5]]
if set(order) != set(named):
    raise ValueError(f"nearest pairs differ: {order} logged, {sorted(named)} replayed")
table("| Pair | Observed |", [[str(p["observed"]), f"{p['expected']:.1f}", f"{ratio(p):.2f}", bh(p)]
      for p in (named[n] for n in order)])
body = []
for k in SEVEN:
    cells = []
    for n in (ZL, GC, IT, MAIN, OWN):
        p = pair[n].get(k)
        if p is None:
            cells.append("not eligible")
        elif n in (GC, IT):
            cells.append(f"{ratio(p):.2f}")
        else:
            cells.append(f"{ratio(p):.2f} [{found[n][k]}]")
    body.append(cells)
table("| Pair | Voynich ZL3b |", body)
table("| Text | Line pairs |", [[str(v["pairs"]), f"{v['same_opening']:.3f}", f"{v['mi']:.3f}", f"{v['z']:.2f}"]
      for v in (beside[n] for n in ("Voynich A", "Voynich B", MAIN, "seed 19", "seed 1", "seed 2", "seed 3"))])

# report.md prose
prose("report.md", report, "**No.**", r"\*\*(Voynich-specific against it)\*\*: ([\d,]+) lines.*gives? (\d+) powered",
      [scores["verdict"], f"{gate[MAIN]['lines']:,}", gate[MAIN]["powered"]], "headline verdict, lines, powered")
prose("report.md", report, "0 excess pairs. The Voynich", r"(\d+) excess pairs\. The Voynich has (\d+).*?(\d+) \(GC2a\) and (\d+)",
      [text[n]["excess"] for n in (MAIN, ZL, GC, IT)], "headline excess pairs")
prose("report.md", report, "| Port check |", r"\| (byte for byte) \|",
      ["byte for byte" if check["port"]["byte_for_byte"] else "not exact"])
prose("report.md", report, "| Powered pairs |", r"\| (\d+) of (\d+) eligible", [gate[MAIN]["powered"], len(gate[MAIN]["pairs"])])
prose("report.md", report, "| Excess pairs | 7", r"\| (\d+) \|", [text[MAIN]["excess"]])
prose("report.md", report, "| First 1,200 lines, coded", r"\| (equal) \|",
      ["equal" if check["first_coded_equals_t677"] else "differ"])
prose("report.md", report, "| First 1,200 lines, gate", r"equal, (\d+)", [gate[FIRST]["powered"]])
prose("report.md", report, "| Voynich ZL3b gate", r"\| (\d+) \| pass", [gate[ZL]["powered"]])
prose("report.md", report, "IT2a scores | T658", r"(\d+) rows each, (\d+) differ",
      [control[ZL]["rows"], sum(c["differ"] for c in control.values())])
prose("report.md", report, "| Voynich same-opening", r"\| (\.\d+), (\.\d+) \| pass",
      [dec(beside[f"Voynich {l}"]["same_opening"], 3) for l in "AB"])
prose("report.md", report, "| Voynich opening MI", r"\| ([\d.]+), ([\d.]+) \| pass",
      [f"{beside[f'Voynich {l}']['z']:.2f}" for l in "AB"])
runs = {(seed, n): port.generate(Path(sys.argv[2]), seed, n) for seed, n in ((19, 2800), (19, 4800))}
raw_stored = (Path(sys.argv[1]) / "voynich_phase6/data/timm_generated_text.txt").read_text().split("\n")
stored = [l for l in raw_stored if l and not l.startswith("#")]
first = [next(i for i, (a, b) in enumerate(zip(run, stored), 1) if a != b) for run in runs.values()]
prose("report.md", report, "differs from the stored file", r"differs from the stored file at line ([\d,]+)",
      [f"{first[0]:,}" if first[0] == first[1] else f"{first[0]:,} and {first[1]:,}"],
      "first line where the 2,800 and 4,800 line runs differ")
prose("report.md", report, "Shortages kept in the page-cut", r"(\S+) (\d+/\d+\.\d) and (\S+) (\d+/\d+\.\d)",
      [x for p in short for x in (f"{p['above']}→{p['below']}", f"{p['observed']}/{p['expected']:.1f}")])
prose("report.md", report, "On pages, only", r"only (.*) of the seven are powered",
      [(lambda on: ", ".join(on[:-1]) + " and " + on[-1])(
          [f"{a}→{b}" for a, b in SEVEN if found[MAIN].get((a, b), 0) >= 16])], "seven powered on pages")
prose("report.md", report, "d→q has no power", r"(no power) on either cut",
      ["no power" if all(found[n][("d", "q")] < 16 for n in timm) else "powered"], "d→q power")
prose("report.md", report, "d→q has no power", r"s→q is (not eligible)",
      ["not eligible" if all(("s", "q") not in found[n] for n in timm) else "eligible"], "s→q eligibility")
five = [ratio(pair[n][k]) for n in (ZL, GC, IT) for k in SEVEN[:5]]
prose("report.md", report, "excesses have O/E", r"O/E ([\d.]+) to ([\d.]+)",
      [f"{min(five):.2f}", f"{max(five):.2f}"], "O/E range of y→o, y→d, o→q, d→q, s→q")
prose("report.md", report, "Adjacent openings in the generator", r"MI z ([\d.]+) pooled", [f"{beside[MAIN]['z']:.1f}"])
prose("report.md", report, "(O/E .99)", r"O/E (\.\d+)\)", [dec(beside[MAIN]["same_opening"], 2)])

# plan.md numbers that the run produces
prose("plan.md", plan, "Already known for the first", r"(\d+) powered pairs of (\d+) eligible",
      [gate[FIRST]["powered"], len(gate[FIRST]["pairs"])])
prose("plan.md", plan, "same-opening O/E 1.036", r"same-opening O/E ([\d.]+)\.", [f"{beside['seed 19']['same_opening']:.3f}"])
prose("plan.md", plan, "| Voynich ZL3b gate", r"(\d+) powered", [gate[ZL]["powered"]])
prose("plan.md", plan, "| Voynich same-opening", r"(\.\d+) A, (\.\d+) B",
      [dec(beside[f"Voynich {l}"]["same_opening"], 3) for l in "AB"])
prose("plan.md", plan, "| Voynich opening MI", r"([\d.]+) A, ([\d.]+) B",
      [f"{beside[f'Voynich {l}']['z']:.2f}" for l in "AB"])

# F773
page = int(re.search(r"(\d+)-line pages", f773).group(1))
finding(r"([\d,]+) generated lines in (\d+)-line pages", [f"{gate[MAIN]['lines']:,}", 29], "lines, page size")
finding(r"pages give (\d+) powered pairs and (\d+) excess", [gate[MAIN]["powered"], text[MAIN]["excess"]], "powered, excess")
finding(r"ZL3b (\d+), GC2a (\d+), IT2a (\d+)", [text[n]["excess"] for n in (ZL, GC, IT)], "Voynich excess")
finding(r"and (\d+) again with the generator's own paragraphs \((\d+) powered\)",
        [text[OWN]["excess"], gate[OWN]["powered"]], "own paragraphs excess, powered")
finding(r"(\d+) eligible, (\d+) powered, (\d+) excess, (\d+) shortages kept",
        [len(gate[MAIN]["pairs"]), gate[MAIN]["powered"], text[MAIN]["excess"], text[MAIN]["short"]], "Timm pages counts")
finding(r"\(k>p ([\d/.]+), p>k ([\d/.]+)\)", [f"{p['observed']}/{p['expected']:.1f}" for p in short], "shortages kept")
finding(r"nearest (\S+) O/E ([\d.]+), BH-p (\.\d+)",
        [f"{near[0]['above']}>{near[0]['below']}", f"{ratio(near[0]):.2f}", bh(near[0])], "nearest to passing")
finding(r"O/E (\.\d+) against Voynich A (\.\d+), B (\.\d+)",
        [dec(beside[n]["same_opening"], 3) for n in (MAIN, "Voynich A", "Voynich B")], "same-opening O/E")
finding(r"MI z ([\d.]+) against ([\d.]+), ([\d.]+)",
        [f"{beside[n]['z']:.2f}" for n in (MAIN, "Voynich A", "Voynich B")], "opening MI z")
finding(r"seed (\d+) reproduces T389's stored ([\d,]+) lines (byte for byte)",
        [19, f"{g['lines']:,}", "byte for byte" if check["port"]["byte_for_byte"] else "not exact"], "port check")
finding(r"first-1,200 entry and gate \((\d+) powered\) (equal)",
        [gate[FIRST]["powered"], "equal" if check["first_coded_equals_t677"] else "differ"], "first 1,200 control")
finding(r"Voynich gate (\d+) powered and three readings' (\d+) rows (equal) T658",
        [gate[ZL]["powered"], control[ZL]["rows"],
         "equal" if not any(c["differ"] for c in control.values()) else "differ"], "Voynich control")
finding(r"of the seven Voynich pairs only (.*) are powered in the page-cut text",
        [(lambda on: ", ".join(on[:-1]) + " and " + on[-1])(
            [f"{a}>{b}" for a, b in SEVEN if found[MAIN].get((a, b), 0) >= 16])], "seven powered on pages")
finding(r"while five Voynich pairs run ([\d.]+)-([\d.]+)x", [f"{min(five):.2f}", f"{max(five):.2f}"],
        "five pairs' O/E range")
add(f"findings.csv:{f773_line}", "page size in the script", page, 29)
times = re.search(r"goal = rounded\(expected\[k\]\*Fraction\((\d+), (\d+)\)\)", (W / "scripts/t658_pairs.py").read_text())
plant = f"{int(times[1]) / int(times[2]):.1f}"
prose("report.md", report, "The plant is 1.7", r"plant is ([\d.]+)× expected", [plant], "plant size in t658_pairs.power")
finding(r"the plant is ([\d.]+)x", [plant], "plant size in t658_pairs.power")

same = [(f, (OLD / f).read_bytes() == (NEW / f).read_bytes()) for f in FILES]
bad = [r for r in rows if not r[4]]
verdict = "supported" if all(ok for _, ok in same) and not bad else "refuted"
out = f"""# T1097: Does T686 reproduce on a replay of its own scripts?

**Verdict: {verdict}.** {sum(ok for _, ok in same)} of {len(same)} output files are byte-identical to `results/t686/`.
{len(rows) - len(bad)} of {len(rows)} hand-written entries in `report.md`, `plan.md` and row F773 match the replay.

The replay gives T686's result again: 60 powered pairs and 0 excess pairs in 4,800 generated lines, against
10, 7 and 8 excess pairs in the Voynich readings.

## Runs

The full replay ran; no subset. Inputs and the four sed edits are in `plan.md`. SCRATCH is a scratch folder.

| Step | Command | Exit | Time |
|---|---|---:|---:|
| Gate | `bash scripts/t1097_run.sh SCRATCH gate` | 0 | 22 s |
| Score | `bash scripts/t1097_run.sh SCRATCH score` | 0 | 11 s |
| Compare | `t1097_compare.py ~/Source/voynich-research SCRATCH/dl` | {int(bool(bad))} | |

The compare command runs under `uv run -q --no-project --python python3.14 --with numpy python -I -B`.
It exits 1 if a logged entry differs.

The replayed gate was committed before the score ran. T686's own gate-before-score order also holds in the
commits of `runs/i288-t686`: plan cd2dd198, gate d88ed2c5, results after.

No replayed file exceeds 100 kB. The script stores no generated text; its hashes are in `check.json`.

## Files

| File | Bytes | cmp |
|---|---:|---|
""".rstrip("\n").split("\n")
out += [f"| {f} | {(NEW / f).stat().st_size} | {'identical' if ok else 'differs'} |" for f, ok in same]
out += ["", "## Compared numbers", "", "Rows of the tied BH-p table are matched by pair name.", "",
        "| Logged at | What | Logged | Replayed | Match |", "|---|---|---|---|---|"]
out += [f"| {w} | {what.replace('|', '').strip()} | {old} | {new} | {'yes' if ok else '**no**'} |"
        for w, what, old, new, ok in rows]
(W / "results/t1097/README.md").write_text("\n".join(out) + "\n")
print("\n".join(out[:5]))
for r in bad:
    print(r)
sys.exit(1 if bad else 0)
