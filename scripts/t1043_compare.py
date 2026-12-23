"""Compare T1043's replay with results/t380 and F389. Prints markdown; exit 1 on any difference. Usage: t1043_compare.py WORKTREE"""
import csv, json, sys
from pathlib import Path

W = Path(sys.argv[1]); old, new = W / "results/t380", W / "results/t1043/replay"
bad = []


def rows(p):
    out = {}
    for line in p.read_text().splitlines():
        c = [x.strip() for x in line.strip("|").split("|")]
        if line.startswith("|") and len(c) == 6 and c[3].isdigit(): out[tuple(c[:3])] = (c[3], c[4], *c[5].split(" / "))
    return out


print("## Files\n\n| File | cmp |\n|---|---|")
for f in ("t380_ZL3b-n.md", "t380_IT2a-n.md", "zl.log", "it.log"):
    same = (old / f).read_bytes() == (new / f).read_bytes()
    if not same: bad.append(f)
    print(f"| {f} | {'identical' if same else 'DIFFERS'} |")
same = sorted((old / "done.txt").read_text().split("\n")) == sorted((new / "done.txt").read_text().split("\n"))
if not same: bad.append("done.txt")
print(f"| done.txt (line order ignored) | {'identical' if same else 'DIFFERS'} |")
same = (new / "raw/t380_IT2a-n.md").read_bytes() == (old / "t380_IT2a-n.md").read_bytes()
if not same: bad.append("raw md")
print(f"| raw/t380_IT2a-n.md (logged run) | {'identical' if same else 'DIFFERS'} |")

R = {}
print("\n## Every table number\n\nEach cell is n, z, matched in-line 5th pct / median.\n")
print("| Set | Text | Pairs | Kind | T380 | Replay | Same |\n|---|---|---|---|---|---|---|")
for s, f in (("ZL", "t380_ZL3b-n.md"), ("IT", "t380_IT2a-n.md")):
    a, b = rows(old / f), rows(new / f); R[s] = b
    if a.keys() != b.keys() or len(a) != 16: bad.append(f"{f} rows")
    for k in a:
        fa, fb = ("{}, {}, {} / {}".format(*x[k]) for x in (a, b))
        if fa != fb: bad.append(f"{f} {k}")
        print(f"| {s} | {k[0]} | {k[1]} | {k[2]} | {fa} | {fb} | {'yes' if fa == fb else 'NO'} |")
verdicts = [[l for p in (old / f, new / f) for l in p.read_text().splitlines() if l.startswith("- Verdict:")]
            for f in ("t380_ZL3b-n.md", "t380_IT2a-n.md")]
print("\n## Verdict lines\n\n| Set | T380 | Replay |\n|---|---|---|")
for s, (a, b) in zip(("ZL", "IT"), verdicts):
    if a != b: bad.append(f"{s} verdict")
    print(f"| {s} | {a[11:]} | {b[11:]} |")

F = next(r for r in csv.reader(open(W / "findings.csv", newline="")) if r and r[0] == "F389")
text = " ".join(F)
V, L, P = "Voynich A+B", "Latin in the Voynich's lines", "Latin, line-final letter written M"
B, S = "line break", "plant stem"
N, Z, P5, P50 = range(4)
quoted = [  # (F389 phrase, value as F389 gives it, set, row, column)
    ("z -1.2", "-1.2", "ZL", (V, "unmarked", B), Z),
    ("1,302 pairs", "1302", "ZL", (V, "unmarked", B), N),
    ("5th pct 16.9", "16.9", "ZL", (V, "unmarked", B), P5),
    ("median 20.6", "20.6", "ZL", (V, "unmarked", B), P50),
    ("all pairs -1.5", "-1.5", "ZL", (V, "all", B), Z),
    ("(35.8 / 41.3)", "35.8", "ZL", (V, "all", B), P5),
    ("(35.8 / 41.3)", "41.3", "ZL", (V, "all", B), P50),
    ("stems unmarked 419", "419", "ZL", (V, "unmarked", S), N),
    ("z 0.5 (4.2 / 6.4)", "0.5", "ZL", (V, "unmarked", S), Z),
    ("z 0.5 (4.2 / 6.4)", "4.2", "ZL", (V, "unmarked", S), P5),
    ("z 0.5 (4.2 / 6.4)", "6.4", "ZL", (V, "unmarked", S), P50),
    ("A unmarked 0.6 (6.2 / 9.2)", "0.6", "ZL", ("Voynich A", "unmarked", B), Z),
    ("A unmarked 0.6 (6.2 / 9.2)", "6.2", "ZL", ("Voynich A", "unmarked", B), P5),
    ("A unmarked 0.6 (6.2 / 9.2)", "9.2", "ZL", ("Voynich A", "unmarked", B), P50),
    ("B -1.1 (17.5 / 20.3)", "-1.1", "ZL", ("Voynich B", "unmarked", B), Z),
    ("B -1.1 (17.5 / 20.3)", "17.5", "ZL", ("Voynich B", "unmarked", B), P5),
    ("B -1.1 (17.5 / 20.3)", "20.3", "ZL", ("Voynich B", "unmarked", B), P50),
    ("IT2a A+B unmarked -0.9 (15.4 / 18.0)", "-0.9", "IT", (V, "unmarked", B), Z),
    ("IT2a A+B unmarked -0.9 (15.4 / 18.0)", "15.4", "IT", (V, "unmarked", B), P5),
    ("IT2a A+B unmarked -0.9 (15.4 / 18.0)", "18.0", "IT", (V, "unmarked", B), P50),
    ("z 5.5", "5.5", "ZL", (L, "all", B), Z),
    ("(unmarked 6.4)", "6.4", "ZL", (L, "unmarked", B), Z),
    ("all pairs to 2.8", "2.8", "ZL", (P, "all", B), Z),
    ("in-line 5th pct 3.8", "3.8", "ZL", (P, "all", B), P5),
    ("back to 3.8", "3.8", "ZL", (P, "unmarked", B), Z),
    ("(5th pct 1.2)", "1.2", "ZL", (P, "unmarked", B), P5),
]
print("\n## F389's numbers\n\n| F389 says | Set | Row | Column | F389 | Replay | Same |\n|---|---|---|---|---:|---:|---|")
for phrase, val, s, k, c in quoted:
    got = R[s][k][c]; ok = got == val and phrase in text
    if not ok: bad.append(f"F389 {phrase}")
    print(f"| {phrase} | {s} | {', '.join(k)} | {('n', 'z', '5th pct', 'median')[c]} | {val} | {got} | {'yes' if ok else 'NO'} |")
log = json.loads((new / "raw/it_z.json").read_text())
n, z = log[3 * 101]  # fourth block of 101 tests: planted M, unmarked pairs
ok = f"{z:.2f}" == "2.98" and "2.98 < 3" in text and str(n) == R["IT"][(P, "unmarked", B)][N] and len(log) == 16 * 101
if not ok: bad.append("F389 2.98")
print(f"| unmarked 2.98 < 3 | IT | {P}, unmarked, line break | z unrounded | 2.98 | {z:.4f} | {'yes' if ok else 'NO'} |")
print(f"\nDifferences: {len(bad)}" + (": " + "; ".join(bad) if bad else ""))
sys.exit(bool(bad))
