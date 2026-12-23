"""Check every number in T763's README and F876 against the replayed outputs, then write README.md's table.
Usage: t1225_compare.py TREE REPO BIBLES WORK DL   (run from the worktree root; prints the table)"""
import csv
import filecmp
import sys
from pathlib import Path

tree = Path(sys.argv.pop(1)).resolve()
repo = Path(sys.argv[1])
OUT = Path("results/t1225/replay")
sys.path.insert(0, str(tree / "scripts"))
import t763_units as units  # noqa: E402


def read(name):
    with (OUT / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


pos = {(r["reading"], r["parser"], r["scope"], r["unit"]): r for r in read("positions.csv")}


def cell(unit, scope="All", percent=False):
    r = pos["ZL3b", "normal", scope, unit]
    text = f'{r["total_shifted"]}/{r["union"]}'
    if percent:
        text += f' ({100 * int(r["total_shifted"]) / int(r["union"]):.2f}%)'
    return text


rows = []


def check(source, label, logged, got):
    rows.append((source, label, str(logged), str(got), "yes" if str(logged) == str(got) else "NO"))


both = "README, F876"
check(both, "Page opener", "15/196 (7.65%)", cell("page", percent=True))
check(both, "Paragraph head, A", "16/234 (6.84%)", cell("marked-head", "A", True))
check("README", "Paragraph head, B", "7/475 (1.47%)", cell("marked-head", "B", True))
check(both, "Paragraph head, pooled", "23/709 (3.24%)", cell("marked-head", percent=True))
check(both, "T328 paragraph head, pooled", "23/712 (3.23%)", cell("head", percent=True))
check(both, "Line opener", "29/4023 (0.72%)", cell("first", percent=True))
check(both, "Line end", "24/4023 (0.60%)", cell("last", percent=True))
check(both, "Word after drawing gap", "2/733 (0.27%)", cell("after", percent=True))
gap = pos["ZL3b", "normal", "All", "after"]
check("README", "Gap positions moved, added, lost", "1, 1, 0", ", ".join(gap[k] for k in ("changed", "added", "lost")))

lines = units.parse((repo / "voynich_20261028/data/ZL3b-n.txt").read_text().splitlines())
extra = [f"{x.key[0]}.{x.key[1]}" for x in lines if x.lang == "B" and x.start and not x.marked and list(units.selected(x, True))]
check(both, "Extra B @ heads", "f84r.37, f84v.42, f84v.46", ", ".join(extra))
check("README, F876", "IT2a shifted units, all cells", 0,
      sum(int(r["total_shifted"]) for r in pos.values() if r["reading"] == "IT2a"))

for finding, unit, scope, logged in (
        ("F084", "marked-head", "A", "7/234"), ("F124", "page-adjacent", "A", "29/1443"), ("F159", "title", "A", "15/210"),
        ("F203", "second", "A", "16/190"), ("F296", "catch", "All", "18/225"), ("F371", "page", "A", "11/114"),
        ("F373", "section-H-first", "A", "12/179"), ("F380", "plant-page", "All", "10/87"), ("F415", "herb-1", "All", "11/127")):
    parser = "braceless" if finding == "F084" else "normal"
    r = pos["ZL3b", parser, scope, unit]
    check("README, F876", f"{finding} flagged input, {scope} {unit}", logged, f'{r["total_shifted"]}/{r["union"]}')

counts = read("counts.csv")
flagged = {r["id"]: set() for r in counts if r["over_2"] == "1"}
for r in counts:
    if r["over_2"] == "1":
        flagged[r["id"]].add(r["use"])
inputs = sorted(k for k, v in flagged.items() if "input" in v)
others = sorted(k for k in flagged if k not in inputs)
check(both, "Findings above 2% on inputs", "F084 F124 F159 F203 F296 F371 F373 F380 F415", " ".join(inputs))
check(both, "Findings with only another flag", 9, len(others))
check("F876", "F123, F442 among them", "yes", "yes" if {"F123", "F442"} <= set(others) else "no")

check("README", "F296 quire-only subset", "0/17", cell("catch-quire"))
check("README", "F788 cross-break", "8/516", cell("cross"))
check("README", "F788 first-to-second", "22/669", cell("on-break-page"))
for unit, logged in (("opening", "25/711"), ("second-pair", "3/649"), ("middle-pair", "4/1459"), ("last-pair", "1/492")):
    r = pos["ZL3b", "normal", "All", unit]
    check("README", f"F795 {unit} (only opening above 2%)", logged, cell(unit))
check("README", "ZL A opening triples, all", "25/1089", cell("triple", "A"))
check("README", "ZL A opening triples, T319", "5/621", cell("distinct-3", "A"))

scripts, audit, unresolved = read("scripts.csv"), read("finding_audit.csv"), read("unresolved.csv")
check(both, "Python scripts inspected", 1110, len(scripts))
check(both, "Direct T328 importers", 114, sum("import" in r["links"].split() for r in scripts))
check("README", "Reader definitions or paths", 693, int((OUT.parent / "counts.txt").read_text().split()[2]))
check(both, "Findings examined", 852, len(audit))
check(both, "Findings with a candidate script", 730, sum(bool(r["script_candidates"]) for r in audit))
check("README", "Linked paths absent", "F132 F142", " ".join(r["id"] for r in unresolved))

for name in ("positions.csv", "counts.csv", "finding_audit.csv", "scripts.csv", "unresolved.csv", "flagged.md"):
    check("committed file", name, "identical", "identical" if filecmp.cmp(OUT / name, Path("results/t763") / name, False) else "differs")

print("| Source | Number | Logged | Replayed | Same |\n|---|---|---|---|---|")
print("\n".join("| " + " | ".join(r) + " |" for r in rows))
print(f"compared {len(rows)}, different {sum(r[-1] == 'NO' for r in rows)}", file=sys.stderr)
