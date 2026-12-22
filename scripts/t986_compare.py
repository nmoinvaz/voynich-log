"""Compare the T524 replay with the logged files and row F591.
Usage (from the worktree root): python3 -I -B scripts/t986_compare.py SCRATCH"""
import csv, hashlib, json, statistics, sys
from pathlib import Path

old, new = Path("results/t524"), Path(sys.argv[1]) / "res/t524"
texts = sorted(old.glob("*.lines.jsonl")) + sorted(old.glob("*.layout.json"))
print("texts identical", sum(p.read_bytes() == (new / p.name).read_bytes() for p in texts), "of", len(texts))
for f in ("controls.md", "t524.json", "t524.svg"):
    print(f, "identical" if (old / f).read_bytes() == (new / f).read_bytes() else "differs")
a, b = (old / "t524.md").read_text(), (new / "t524.md").read_text()
print("t524.md generated part", "identical" if a.startswith(b) and a[len(b):].startswith("\n## Reading") else "differs")

R = json.loads((new / "t524.json").read_text())
V, M, S = R["voynich"], R["median"], R["seeds"]
T9 = json.loads(Path("results/t509/t509.json").read_text())
med = statistics.median
T9MD = Path("results/t509/t509.md").read_text().split("\n")
t509 = lambda label: next(x for x in T9MD if x.startswith(f"| {label} |")).split("|")[3].strip().replace(",", "")
pc = lambda v: f"{v * 100:.1f}"
s = lambda v: f"{v:+.3f}".replace("0.", ".", 1)
d = lambda v: f"{v:.3f}".lstrip("0")
both = lambda f: f"{f('A')} / {f('B')}"
tr = lambda L, k: med(S[f"{L}|{i}"]["t448"][k] for i in range(550, 555))
passing = lambda L, ok: sum(ok(S[f"{L}|{i}"]) for i in range(550, 555))
always = lambda L: set.intersection(*(set(S[f"{L}|{i}"]["misses"]) for i in range(550, 555)))
rel = lambda L, k, x: abs(x[k] - V[L][k]) / V[L][k]
gates = sum(passing(L, lambda x: rel(L, "split", x) <= .25 and rel(L, "single", x) <= .10 and rel(L, "edge", x) <= .25) for L in "AB")
h2 = lambda L: passing(L, lambda x: all(abs(x[k] - V[L][k]) <= .15 for k in ("h2c", "h2g")))
ctl = R["control"].values()
rows = [
    ("F591 split share A / B, %", "26.7 / 38.6", both(lambda L: pc(M[L]["split"]))),
    ("F591 split share Voynich, %", "33.2 / 41.2", both(lambda L: pc(V[L]["split"]))),
    ("F591 singletons A / B, %", "72.7 / 72.3", both(lambda L: pc(M[L]["single"]))),
    ("F591 singletons Voynich, %", "68.8 / 67.9", both(lambda L: pc(V[L]["single"]))),
    ("F591 edge excess A / B", "+.127 / +.238", both(lambda L: s(M[L]["edge"]))),
    ("F591 edge excess Voynich", "+.138 / +.250", both(lambda L: s(V[L]["edge"]))),
    ("F591 reader, lowest and highest, %", "99.38 / 99.50", f"{min(ctl) * 100:.2f} / {max(ctl) * 100:.2f}"),
    ("F591 median misses A / B", "6 / 5", both(lambda L: str(M[L]["misses"]))),
    ("F591 traits missed by all ten seeds include", "wordmi, near, drift",
     ", ".join(k for k in ("wordmi", "near", "drift") if k in always("A") & always("B"))),
    ("F591 h2 glyphs A / Voynich", "2.173 / 2.324", f"{M['A']['h2g']:.3f} / {V['A']['h2g']:.3f}"),
    ("F591 h2 glyphs A, past the .15 bar, bit", ".001", d(V["A"]["h2g"] - M["A"]["h2g"] - .15)),
    ("F591 B types per 10k / Voynich", "3118 / 2307", f"{tr('B', 'types'):.0f} / {V['B']['t448']['types']:.0f}"),
    ("F591 B word-length CV / Voynich", ".478 / .354", f"{d(tr('B', 'CV'))} / {d(V['B']['t448']['CV'])}"),
    ("F591 B seed 550 misses", "wordmi, near, drift, types, CV", ", ".join(S["B|550"]["misses"])),
    ("Reading: seeds passing split, singletons and edge", "10", str(gates)),
    ("Reading: B seeds passing h2", "5", str(h2("B"))),
    ("Reading: A h2 glyphs difference, bit", "-.151", s(M["A"]["h2g"] - V["A"]["h2g"])),
    ("Reading: A seeds passing h2", "2", str(h2("A"))),
    ("Reading: fewest misses on any seed above 4", "yes", "yes" if min(len(x["misses"]) for x in S.values()) > 4 else "no"),
    ("Reading: A alone, missed on all five A seeds", "R, halves, Rlast",
     ", ".join(k for k in ("R", "halves", "Rlast") if k in always("A") - always("B"))),
    ("Reading: B alone, missed on all five B seeds", "types, CV",
     ", ".join(k for k in ("types", "CV") if k in always("B") - always("A"))),
    ("Exploratory: T509 median misses (logged t509.json)", "3", str(T9["median"]["misses"])),
    ("Exploratory: types per 10k, T509 (logged t509.md) to T524", "2383 / 3118", f"{t509('Types per 10k tokens')} / {tr('B', 'types'):.0f}"),
    ("Exploratory: word-length CV, T509 to T524", ".384 / .478", f"{d(T9['median']['cv'])} / {d(tr('B', 'CV'))}"),
]
with open("results/t986/numbers.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(("number", "logged", "replayed", "match"))
    for r in rows:
        w.writerow((*r, "yes" if r[1] == r[2] else "NO")); print(r, r[1] == r[2])
