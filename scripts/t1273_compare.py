"""Every number in F889 and T791's report against the recount. Usage: t1273_compare.py SCORE GATE OUT.csv"""
import csv, json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
score, gate = (json.loads(Path(p).read_text()) for p in sys.argv[1:3])
report = (ROOT / "results/t791/t791.md").read_text().split("\n")
rows = []


def row(name, theirs, ours, tol, deciding, ok):
    rows.append([name, theirs, ours, tol, "yes" if deciding else "no",
                 "not testable" if ok is None else "pass" if ok else "FAIL"])


def exact(name, theirs, ours, deciding=True):
    row(name, theirs, ours, "exact", deciding, theirs == ours)


def rounded(name, theirs, ours, places, deciding=True):
    row(name, theirs, f"{ours:.{places + 2}f}", f"equal at {places} decimals", deciding,
        f"{theirs:.{places}f}" == f"{ours:.{places}f}")


def pvalue(name, theirs, ours, deciding=True):
    tol = 3 * math.sqrt(ours * (1 - ours) / 10000)
    row(name, theirs, f"{ours:.5f}", f"{tol:.5f}", deciding, abs(theirs - ours) <= tol)


def count(name, theirs, ours, runs, deciding=True):
    q = ours / runs if 0 < ours < runs else (ours + 1) / (runs + 2)
    tol = 3 * math.sqrt(runs * q * (1 - q))
    row(name, theirs, ours, f"{tol:.1f}", deciding, abs(theirs - ours) <= tol)


shapes = score["shape_units"]
exact("sh units (t791.md:3)", 4001, score["sh_units"])
exact("ch units (t791.md:3)", 8748, score["ch_units"])
for s, n in (("2", 2956), ("3", 459), ("5", 349), ("rare", 237)):
    exact(f"units, shape {s} (README.md:11-16, F889)", n, shapes[s])
for s, n in (("A", 2439), ("B", 2389), ("C", 1378)):
    exact(f"informative words {s} (README.md:20-22)", n, score[s]["mixed"][0])
table = json.loads((ROOT / "results/t442/t442b_tables.json").read_text())["GC"]
exact("sh codes the table maps (README.md:3, F889)", 6, sum(v == "sh" for v in table.values()))
rounded("control gap (README.md:3, t791.md:22, F889)", 10.5, score["control_gap"], 1)
pvalue("control p (README.md:24, t791.md:22, F889)", .0001, score["control_p"])
for s, g in (("2", 9.9), ("3", 13.4), ("5", 13.5), ("rare", 6.9)):
    rounded(f"gap against ch, shape {s} (t791.md:34-37, F889)", g, score["shape_gap"][s], 1)
for s, stat, p, short in (("A", 3.728, .2946, .295), ("B", 3.951, .2767, .277), ("C", 5.983, .1142, .114)):
    rounded(f"statistic {s} (t791.md:28-30)", stat, score[s]["stat"], 3)
    pvalue(f"p {s} (t791.md:28-30)", p, score[s]["p"])
    pvalue(f"p {s} (README.md:3,20-22, F889)", short, score[s]["p"])
exact("verdict refuted: B p > .05 (t791.md:39)", True, score["B"]["p"] > .05)
exact("control passes: gap >= 5, p <= .001", True, score["control_gap"] >= 5 and score["control_p"] <= .001)

ARMS = dict(zip(("shape effect +8", "none", "word clustering", "page clustering", "line clustering",
                 "tied word", "tied page", "tied line"),
                ("plant", "none", "word", "page", "line", "tied_word", "tied_page", "tied_line")))
for line in report:
    cells = [c.strip() for c in line.split("|")[1:-1]]
    if not cells or cells[0] not in ARMS:
        continue
    mine = gate["arms"][ARMS[cells[0]]]["200"]
    for key, value in zip(("A", "B", "C", "AB", "ABC"), cells[1:6]):
        count(f"gate {cells[0]}, {key} (t791.md gate table)", int(value), mine[key], 200)
    side, bar = cells[6].split()
    key = "ABC" if cells[7] == "all three" else "AB"
    ok = mine[key] >= int(bar) if side == ">=" else mine[key] <= int(bar)
    exact(f"gate {cells[0]}, bar {side} {bar} on {key} passes", True, ok)

FIRST = {"plant": (175, 184, 167), "none": (15, 11, 5), "word": (57, 12, 7), "page": (8, 50, 4),
         "line": (11, 13, 3), "tied_word": (192, 8, 8), "tied_page": (11, 200, 11), "tied_line": (200, 200, 200)}
for arm, values in FIRST.items():
    for key, value in zip(("A", "B", "AB"), values):
        count(f"first gate {arm}, {key} (plan.md:28-35)", value, gate["arms"][arm]["200"][key], 200, False)
plant = gate["arms"]["plant"]["all"]
for key, value in (("C", 652), ("AB", 875), ("ABC", 617)):
    count(f"line count, plant 1000 runs, {key} (plan.md:39)", value, plant[key], 1000, False)
count("line count, tied line 200 runs, C (plan.md:39)", 16, gate["arms"]["tied_line"]["200"]["C"], 200, False)
three = gate["arms"]["plant3"]["all"]
row("+8 on shape 3 alone, % found (README.md:45, F889)", "49 to 64",
    " ".join(f"{k} {three[k] / 10:.1f}" for k in ("A", "B", "C", "AB", "ABC")), "none: design not stated", False, None)

with open(sys.argv[3], "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "T791", "recount", "tolerance", "deciding", "pass"])
    w.writerows(rows)
decide = [r for r in rows if r[4] == "yes"]
print(f"deciding {sum(r[5] == 'pass' for r in decide)}/{len(decide)} pass")
for r in rows:
    if r[5] != "pass":
        print(r)
