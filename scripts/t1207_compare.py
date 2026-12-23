"""Check every number T658 published against the replay's output files.
Usage: t1207_compare.py  (from the worktree root)"""
import csv
import re
from fractions import Fraction
from pathlib import Path

OLD, NEW = Path("results/t658"), Path("results/t1207/replay")
README, AMEND = OLD / "README.md", OLD / "amendment.md"


def rows(path, heading):
    body = path.read_text().split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
    cells = [[c.strip() for c in s.strip("|").split("|")] for s in body.splitlines() if s.startswith("|")]
    return [dict(zip(cells[0], r)) for r in cells[2:]]


def where(path, text):
    for i, line in enumerate(path.read_text().splitlines(), 1):
        if text in line:
            return f"{path}:{i}"
    raise ValueError(f"{text!r} not in {path}")


tables, controls = NEW / "tables.md", NEW / "controls.md"
readings = {n: {(r["Above"], r["Below"]): r for r in rows(tables, n)} for n in ("ZL3b", "GC2a", "IT2a")}
rep = [(r["Above"], r["Below"]) for r in rows(tables, "Replications")]
ratio = {n: {k: int(v[k]["Observed"]) / float(v[k]["Expected"]) for k in rep} for n, v in readings.items()}
joint, audit = rows(tables, "Joint controls on ZL"), rows(tables, "Audit with amendment")
original = rows(controls, "Joint controls on ZL")
single = rows(tables, "ZL single-pair controls")
text = tables.read_text()

passed = {n: {k for k, r in v.items() if r["Pass"] == "yes"} for n, v in readings.items()}
excess = {n: {k for k, r in v.items() if int(r["Observed"]) > float(r["Expected"])} for n, v in readings.items()}
both = {k for k in passed["ZL3b"] & passed["GC2a"] if (k in excess["ZL3b"]) == (k in excess["GC2a"])}
dropped = sorted(both - set(rep), key=list(readings["ZL3b"]).index)
extra = sum(int(r["Additional"]) for r in original)
shared_short = sum(r["Direction"] == "shortage" and r["Shared-with-plant"] == "yes" for r in audit)
hidden = sum(r["Displaced-by"] != "—" for r in audit)
left = sum(int(r["Additional"]) for r in joint)
found = sum(r["Recovered"] == "3" for r in joint)
clean = sum(r["Null-hits"] == "0" for r in joint)
power = sum(int(r["Detected"]) >= 16 for r in single)
unreachable = sum(r["Feasible"] == "False" for r in single)
t19 = [r for r in audit if r["Trial"] == "19" and r["Pair"] == "sh→q"]
t19_kept = len(t19) == 1 and t19[0]["Direction"] == "shortage" and t19[0]["Displaced-by"] == "—"
codes = dict(re.findall(r"^(\S+) exit=(\d+)", (NEW / "exit_codes.txt").read_text(), re.M))

out, bad = ["| # | Published at | Quantity | T658 | Replay | Same |", "|---:|---|---|---|---|---|"], []


def check(at, what, old, new):
    same = str(old) == str(new)
    out.append(f"| {len(out) - 1} | {at} | {what} | {old} | {new} | {'yes' if same else 'NO'} |")
    if not same:
        bad.append(what)


def r2(values):
    return f"{min(values):.2f}-{max(values):.2f}"


check(where(README, "of 89 eligible"), "eligible pairs", 89, len(single))
check(where(README, "Seven of 89"), "replicated pairs", 7, len(rep))
published = {("y", "o"): (1.272, 1.308, 1.294), ("y", "d"): (1.280, 1.248, 1.286),
             ("o", "q"): (1.392, 1.377, 1.399), ("d", "q"): (1.361, 1.314, 1.362),
             ("s", "q"): (1.260, 1.298, 1.288), ("q", "ch"): (1.698, 1.603, 1.734),
             ("q", "sh"): (1.635, 1.542, 1.615)}
for k, values in published.items():
    for n, old in zip(readings, values):
        check(where(README, f"| {k[0]} | {k[1]} |"), f"O/E {k[0]}→{k[1]} {n}", f"{old:.3f}", f"{ratio[n][k]:.3f}")
check(where(README, "They include the four"), "T586 pairs among the seven", 4,
      len({("o", "q"), ("q", "ch"), ("q", "sh"), ("d", "q")} & set(rep)))
check(where(README, "All seven also pass"), "of the seven, pass in IT2a in excess", 7,
      len(set(rep) & passed["IT2a"] & excess["IT2a"]))
check(where(README, "Five pairs involve q"), "of the seven, pairs with q", 5, sum("q" in k for k in rep))
for n, old in (("ZL3b", "63/23"), ("GC2a", "62/25")):
    r = next(r for r in rows(tables, "Reference controls") if r["Reading"] == n)
    check(where(OLD / "plan.md", "63/23"), f"q above ch forward/reverse {n}", old, f"{r['Forward']}/{r['Reverse']}")
check(where(README, "Of 28 additional"), "additional calls, original control", 28, extra)
check(where(README, "25"), "additional calls that are shortages sharing a row or column", 25, shared_short)
check(where(AMEND, "25 were deficits"), "the same count in amendment.md", 25, shared_short)
check(where(README, "Original additional calls"), "original additional calls per trial", "1.40", f"{extra / 20:.2f}")
check(where(README, "Displaced calls"), "displaced calls", "24/28", f"{hidden}/{extra}")
check(where(README, "Remaining additional"), "remaining additional calls per trial", "0.20", f"{left / 20:.2f}")
check(where(README, "Trials recovering"), "trials recovering all three", "20/20", f"{found}/20")
check(where(README, "Unplanted trials"), "unplanted trials with no calls", "19/20", f"{clean}/20")
check(where(README, "Trial 19"), "trial 19 sh→q shortage still counted", True, t19_kept)
check(where(README, "Single pairs reaching"), "single pairs at 16/20 or better", "51/89", f"{power}/{len(single)}")
check(where(README, "Fourteen pairs"), "pairs unable to reach their target", 14, unreachable)
check(where(README, "Ten pairs passed"), "same direction in ZL and GC before filter", 10, len(both))
check(where(README, "The three deficits"), "deficits removed by the filter", "q→t, y→q, s→ch",
      ", ".join("→".join(k) for k in dropped if k not in excess["ZL3b"]))
check(where(README, "test \"$status\""), "original control exit code", 1, codes["original"])

log = Path("findings.csv")
at = where(log, "F740,T658")
claim = next(r for r in csv.reader(log.open()) if r and r[0] == "F740")
check(at, "F740 verdict: rule's call", "Few. 7/89", f"{re.search(r'^(Few)\. (7/89)', text, re.M)[1]}. {len(rep)}/{len(single)}")
for k, old in zip(published, ("1.27", "1.28", "1.39", "1.36", "1.26", "1.70", "1.64")):
    assert old in claim[4]
    check(at, f"F740 ratio {k[0]}→{k[1]} (ZL)", old, f"{ratio['ZL3b'][k]:.2f}")
for n, old in (("GC2a", "1.25-1.60"), ("IT2a", "1.29-1.73")):
    assert old in claim[5]
    check(at, f"F740 ratio range {n}", old, r2(ratio[n].values()))
for what, col, old, new in (
        ("F740 pairs passing before the amendment", 5, "10 pairs", f"{len(both)} pairs"),
        ("F740 triple plants found", 6, "20/20", f"{found}/20"),
        ("F740 unplanted shuffles with no call", 6, "19/20", f"{clean}/20"),
        ("F740 extra calls per trial, registered", 6, "1.40", f"{extra / 20:.2f}"),
        ("F740 25 of 28 (see note 1)", 6, "25 of 28", f"{shared_short} of {extra}"),
        ("F740 extra calls per trial, amended", 6, "0.20", f"{left / 20:.2f}"),
        ("F740 pairs detected 16/20 at 1.70", 6, "51 of 89", f"{power} of {len(single)}")):
    assert old in claim[col], (what, old)
    check(at, what, old, new)

print("\n".join(out))
print(f"\n{len(out) - 2} compared, {len(bad)} differ.")
print("\nThe differing ratios in the tables files, which are byte-identical:\n")
print("| Pair | Reading | Observed | Expected | O/E | Ratio column | T658 line | Replay line |")
print("|---|---|---:|---:|---:|---:|---|---|")
for n, a, b in (("IT2a", "y", "o"), ("IT2a", "y", "d"), ("ZL3b", "q", "sh")):
    r = readings[n][a, b]
    lines = []
    for f in (OLD / "tables.md", tables):
        body = f.read_text()
        start = body.index(f"\n## {n}\n")
        lines.append(f"{f}:{body[:body.index(f'| {a} | {b} |', start)].count(chr(10)) + 1}")
    print(f"| {a}→{b} | {n} | {r['Observed']} | {r['Expected']} | "
          f"{int(r['Observed']) / float(r['Expected']):.6f} | {r['Ratio']} | {lines[0]} | {lines[1]} |")
raise SystemExit(bool(bad))
