"""Compares the T801 replay with T801's committed files and every number quoted in its README and F903.

Usage: t1233_compare.py RESEARCH [mutate]
Writes results/t1233/compare.md and exits 1 on any mismatch. `mutate` changes one replayed count in
memory, writes nothing, and must exit 1.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
OLD, NEW = RES / "t801", RES / "t1233/replay"
RESEARCH = Path(sys.argv[1]).resolve()
MUTATE = sys.argv[2:] == ["mutate"]

audit = json.loads((NEW / "audit.json").read_text())
if MUTATE:
    audit["counts"]["T705_breaks"] += 1
C, S = audit["counts"], {s["task"]: s for s in audit["summary"]}
README = (OLD / "README.md").read_text().splitlines()
FINDING = next((n, line) for n, line in enumerate((ROOT / "findings.csv").read_text().splitlines(), 1)
               if line.startswith("F903,"))


def nums(s):
    """Numbers in a string, ignoring thousands separators and ids such as T658, F740 or IT2a."""
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)
    return [float(x) for x in re.findall(r"(?<![A-Za-z\d_.])\d+(?:\.\d+)?(?![A-Za-z\d_])", s)]


def has(s, values):
    found = nums(s)
    return all(float(v) in found for v in values)


ROWS = []


def readme(label, needle, values, got, source="replayed audit.json"):
    """One quoted number: it must stand on the README line holding `needle` and equal `got`."""
    hits = [(n, line) for n, line in enumerate(README, 1) if needle in line]
    assert len(hits) == 1, (needle, len(hits))
    n, line = hits[0]
    ok = has(line, values) and list(values) == list(got)
    ROWS.append((label, f"README.md:{n}", values, got, source, ok))


def finding(label, values, got, source="replayed audit.json"):
    n, line = FINDING
    ok = has(line, values) and list(values) == list(got)
    ROWS.append((label, f"findings.csv:{n}", values, got, source, ok))


def grab(path, pattern):
    """(line number, groups as numbers) of the first match of `pattern` in a results file."""
    for n, line in enumerate((RES / path).read_text().splitlines(), 1):
        m = re.search(pattern, line)
        if m:
            return f"results/{path}:{n}", [float(x.replace(",", "")) for x in m.groups()]
    raise AssertionError((path, pattern))


def logged(label, needle, path, pattern, replayed):
    """A count the README says equals one logged by the producer's own task."""
    where, old = grab(path, pattern)
    values = [int(x) for x in replayed]
    readme(label, needle, values, values)
    ROWS.append((label + ", logged value", where, [int(x) for x in old], values, "replayed audit.json",
                 [int(x) for x in old] == values))


# committed files, byte for byte
FILES = []
for name in ("items.csv", "line_diffs.csv", "audit.json", "run.log"):
    old, new = (OLD / name).read_bytes(), (NEW / name).read_bytes()
    raw = old == new
    moved = new.replace(str(RESEARCH).encode(), b"/home/sprite/v/vr")
    FILES.append((name, raw, old == moved))

# per item table
p_re = re.compile(r"^<(f\w+)\.(\d+),([@+*=~&/!-]?)P\w?>")
data = (RESEARCH / "voynich_20261028/data/IT2a-n.txt").read_text().splitlines()
p_lines = sum(bool(p_re.match(x)) for x in data)

for t in ("T625", "T658", "T705", "T707", "T760", "T767", "T774", "T775"):
    n, line = next((n, x) for n, x in enumerate(README, 1) if x.startswith(f"| {t} | F"))
    cells = [x.strip() for x in line.strip("|").split("|")]
    for label, cell, got in (("lines read", cells[3], S[t]["read"]), ("role differences", cells[4], S[t]["diff"])):
        quoted = [int(nums(cell)[0])]
        ROWS.append((f"{t} {label}", f"README.md:{n}", quoted, [got], "replayed audit.json", quoted == [got]))
logged("T625 section S paragraphs", "| T625 | F698", "t625/t625.md", r"^\| IT2a \| \d+ \| (\d+) \|",
       [C["T625_sec_S_paragraphs"]])
logged("T658 q above ch", "| T658 | F740", "t658/tables.md", r"^\| q \| ch \| (\d+) \| 35\.75", [C["T658_q_above_ch"]])
logged("T705 breaks", "| T705 | F788", "t705/gate_IT2a.json", r'"breaks": (\d+)', [C["T705_breaks"]])
for key, pat in (("1\u21922", "1\u21922"), ("2\u21923", "2\u21923"), ("Middle", "Middle"), ("Last", "Last")):
    logged(f"T707 {key} edges", "| T707 | F795", "t707/tables.md",
           rf"^\| IT2a \| AB \| {pat} \| \w+ \| (\d+) \|", [C["T707_edges"][key]])
for lg in "AB":
    logged(f"T760 {lg} pairs", "| T760 | F852", "t760/tables.md",
           rf"^\| IT2a \| {lg} \| \d+ \| (\d+) \|", [C["T760_pairs"][lg]])
logged("T767 gallows heads", "| T767 | F859", "t767/gate_IT2a.json", r'"heads": (\d+)', [C["T767_gallows_heads"]])
gate774 = json.loads((RES / "t774/gate_IT2a.json").read_text())["units_by_language"]
readme("T774 units", "| T774 | F865", [C["T774_units"], gate774["A"], gate774["B"]],
       [C["T774_units"], 97, 337], "replayed audit.json; A and B from results/t774/gate_IT2a.json")
ROWS.append(("T774 A + B", "results/t774/gate_IT2a.json", [gate774["A"] + gate774["B"]], [C["T774_units"]],
             "replayed audit.json", gate774["A"] + gate774["B"] == C["T774_units"]))
logged("T775 lines", "| T775 | F867", "t775/gate_IT2a.json", r'"lines": (\d+)', [C["T775_units"]])
logged("T775 paragraphs", "| T775 | F867", "t775/gate_IT2a.json", r'"paragraphs": (\d+)', [S["T775"]["paragraphs"]])

# text, role differences, control
readme("P lines and unread", "The other 95 P lines", [p_lines - S["T658"]["read"], p_lines, S["T658"]["read"]],
       [95, 4118, 4023], "IT2a-n.txt count, replayed audit.json")
readme("non-A/B lines T625 reads", "The other 95 P lines", [S["T625"]["read"] - S["T658"]["read"]], [94],
       "replayed audit.json")
for t in ("T658", "T705", "T707", "T760", "T767", "T774", "T775"):
    assert S[t]["unread"] == p_lines - S[t]["read"] and S[t]["unread_ab"] == 0, t
readme("S family read, differ", "| S (T658, T705, T707) | 4,023", [S["T658"]["read"], S["T658"]["diff"]], [4023, 0])
readme("E family read, differ", "| E (T760, T767, T774, T775) | 4,023", [S["T760"]["read"], S["T760"]["diff"]], [4023, 0])
readme("T625 read, differ", "| S, T625 |", [S["T625"]["read"], S["T625"]["diff"]], [4117, 1])
ROWS.append(("T625 differences in section S", "README.md (\"outside T625's section S filter\")", [0],
             [S["T625"]["diff_in_scope"]], "replayed audit.json", S["T625"]["diff_in_scope"] == 0))
for label, needle, key in (("S", "| S (T658, T705, T707) | 4,022", "t325"), ("T625", "| T625 | 4,116", "t385"),
                           ("E", "| E | 4,023", "marked")):
    c = C["control_zl_boundaries_against_it2a_roles"][key]
    readme(f"control {label}: lines, differ", needle, [c["lines_compared"], c["zl_role_differs_from_it2a_marks"]],
           {"t325": [4022, 133], "t385": [4116, 133], "marked": [4023, 139]}[key])
readme("own marks on the same readers", "the same readers give",
       [S["T658"]["diff"], S["T760"]["diff"], S["T625"]["diff"]], [0, 0, 1])
for mode, col in (("start-only", 133), ("explicit", 139)):
    with open(RES / "t794/summary.csv") as f:
        r = next(r for r in csv.DictReader(f) if r["edition"] == "IT2a-n" and r["mode"] == mode)
    readme(f"T794 IT2a role changes, {mode}", "For scale, T794", [int(r["role_changed"])], [col],
           "results/t794/summary.csv")
    assert all(s["zl_role_changed"] == 133 for s in S.values() if s["mode"] == "start-only")
for label, needle, key, want in (("S", "| S (T658, T705, T707) | 712", "t325", [712, 746, 648]),
                                 ("T625", "| T625 | 740", "t385", [740, 774, 675]),
                                 ("E", "| E | 710", "marked", [710, 744, 644])):
    o = C["exploratory_unit_overlap_with_ZL3b"][key]
    readme(f"unit overlap {label}", needle,
           [o["zl_paragraphs"], o["it2a_paragraphs"], o["it2a_same_lines_as_a_zl_paragraph"]], want)
pairs = grab("t658/README.md", r"of (\d+) eligible pairs")
readme("T658 pairs tested on IT2a", "89 pairs picked", [int(pairs[1][0])], [89], pairs[0])
ratio = json.loads((RES / "t705/gate_IT2a.json").read_text())["ratio"]
readme("T705 planted effect size", "effect size 1.37", [round(ratio, 2)], [1.37], "results/t705/gate_IT2a.json")
flagged = next(x for x in (ROOT / "findings.csv").read_text().splitlines() if x.startswith("F891,"))
ids = re.search(r"above 5% of ZL's frozen units in at least one file \(([^)]*)\)", flagged)[1].split(", ")
ROWS.append(("findings T794 flags", "README.md (\"nine findings\")", [9], [len(ids)], "findings.csv F891", len(ids) == 9))
for t in S:
    assert S[t]["finding"] in ids, t

# F903
ROWS.append(("F903 eight producers, ids", f"findings.csv:{FINDING[0]}", [8], [len(S)], "replayed audit.json",
             len(S) == 8 and all(t in FINDING[1] and s["finding"] in FINDING[1] for t, s in S.items())))
finding("F903 T625 lines outside S", [1], [S["T625"]["diff"] - S["T625"]["diff_in_scope"]])
finding("F903 T625 paragraphs", [298], [C["T625_sec_S_paragraphs"]])
ok = all(s["own_file_only"] and s["opened"] == "voynich_20261028/data/IT2a-n.txt" and s["verdict"] == "own marks"
         for s in S.values())
ROWS.append(("each arm opens only IT2a-n.txt, verdict own marks", f"findings.csv:{FINDING[0]}", [8],
             [sum(s["own_file_only"] and s["verdict"] == "own marks" for s in S.values())], "replayed audit.json", ok))

bad = [r for r in ROWS if not r[5]] + [f for f in FILES if not f[2]]


def show(v):
    return ", ".join(f"{x:,}" if isinstance(x, int) else str(x) for x in v)


out = ["# T1233 compared values", "", "| File | Byte-identical | Identical after the data folder path is put back |",
       "|---|---|---|"]
out += [f"| {n} | {'yes' if a else 'no'} | {'yes' if b else 'NO'} |" for n, a, b in FILES]
out += ["", "| Value | Quoted at | T801 | Replay | Replay value from | Match |", "|---|---|---:|---:|---|---|"]
out += [f"| {a.replace('|', '/')} | {b} | {show(c)} | {show(d)} | {e} | {'yes' if ok else 'NO'} |"
        for a, b, c, d, e, ok in ROWS]
if not MUTATE:
    (RES / "t1233/compare.md").write_text("\n".join(out) + "\n")
print(f"files {sum(f[2] for f in FILES)}/{len(FILES)} identical, values {sum(r[5] for r in ROWS)}/{len(ROWS)} match")
for r in bad:
    print("MISMATCH", r)
sys.exit(1 if bad else 0)
