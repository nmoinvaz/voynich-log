"""T1087: compare the replay with results/t590, the grid texts at 7b5f1af and the logged numbers.
Usage: python3.14 -I -B t1087_compare.py OLDGRID PAGES_STDOUT"""
import csv, hashlib, json, re, statistics, sys
from pathlib import Path

W = Path(__file__).resolve().parent.parent
OLD, OUT = W / "results/t590", W / "results/t1087/replay"
OLDGRID, PAGES = Path(sys.argv[1]), Path(sys.argv[2]).read_text()
LIMIT = 100_000
NUM = re.compile(r"[-+]?\d[\d,]*(?:\.\d+)?")
HOST = "scripts/t590_section_leaves.py on T588"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
med = statistics.median


def leaves(x, at=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{at}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, f"{at}/{i}")
    else: yield at, x


def numbers(x): return sum(isinstance(v, (int, float)) and not isinstance(v, bool) for _, v in leaves(x))


files, diffs = [], []
for old in sorted(p for p in OLD.iterdir() if p.name not in ("plan.md", "reading.md", "TEXTS.md")):
    new = OUT / old.name
    if not new.exists(): files.append([old.name, "", "missing", ""]); continue
    a, b = old.read_text(), new.read_text()
    same, count, how = a == b, "", "byte-identical"
    if old.name == "t590.md":
        a = a.removesuffix((OLD / "reading.md").read_text().rstrip() + "\n").rstrip() + "\n"
        same, how = a == b, "identical without the reading.md tail"
    if old.name == "t590.svg":
        cut = lambda t: [ln for ln in t.splitlines() if HOST not in ln]
        same = cut(a) == cut(b)
        how = "byte-identical" if a == b else "identical without the host footnote line"
        a, b = "\n".join(cut(a)), "\n".join(cut(b))
    if old.name == "run.log":
        rows = lambda t: sorted(re.sub(r"^\d+ / \d+ ", "", ln) for ln in t.splitlines())
        same = rows(a) == rows(b)
        how = "byte-identical" if a == b else "same lines, order and counter aside"
    if old.suffix == ".json":
        x, y = dict(leaves(json.loads(a))), dict(leaves(json.loads(b)))
        count = numbers(json.loads(a))
        diffs += [(old.name, k, x.get(k), y.get(k)) for k in sorted(x.keys() | y.keys()) if x.get(k) != y.get(k)]
    elif old.suffix in (".md", ".log"):
        count = len(NUM.findall(a))
    files.append([old.name, count, how if same else "DIFFERS", sha(new)[:12]])

grid = sorted(p for p in OLDGRID.iterdir())
grid_same = sum((OUT / "grid" / p.name).exists() and p.read_bytes() == (OUT / "grid" / p.name).read_bytes() for p in grid)
grid_new = len(list((OUT / "grid").iterdir()))

big = sorted(p for p in OUT.rglob("*") if p.is_file() and (p.parent.name == "grid" or p.stat().st_size > LIMIT))
(OUT / "texts.sha256").write_text("".join(f"{sha(p)}  {p.relative_to(OUT)}\n" for p in big))

load = lambda n: json.loads((OUT / n).read_text())
T, G, V, C, P = load("t590.json"), load("grid.json"), load("verdict.json"), load("controls.json"), load("pages.json")
voy = T["voynich"]
texts = lambda L, x, ph, seeds, t: [t[f"x{round(x * 100):03d}_h{round(ph * 1000):03d}_{L}_seed{s}"] for s in seeds]
ver = {L: texts(L, T["chosen"][L]["x"], T["chosen"][L]["ph"], range(950, 955), V) for L in "AB"}
half = {L: [x["sub"]["2"] for x in ver[L]] for L in "AB"}
in3 = [(x, ph) for x in (0, .1, .25, .5) for ph in (.025, .05)
       if all(not {"edge", "R"} & set(r["sub_misses"]) for r in texts("A", x, ph, range(480, 483), G))]
best_a = min(T["cells"]["A"].values(), key=lambda c: c["off_split"])
under = [T["cells"]["A"][f"{x}|{ph}"] for x, ph in ((0.0, .05), (.1, .025), (.25, .025))]
words = {L: " / ".join(f"{sum(r['words'] for r in P[L] if r['half'] == h):,}" for h in (1, 2)) for L in "AB"}
pct = lambda v: f"{v:.1%}"
cell = lambda L: f"x {T['chosen'][L]['x']:g}, p_h {T['chosen'][L]['ph']:g}"

# (where logged, what, logged text, replayed text)
claims = [
    ("F662", "verdict", "refuted", T["verdict"]),
    ("F662", "B cell", "x 0.5, p_h 0.05", cell("B")),
    ("F662", "B edge excess, scribe", "+0.268", f"{med(x['gates']['edge'] for x in half['B']):+.3f}"),
    ("F662", "B edge excess, Voynich half 2", "+0.251", f"{voy['B']['2']['gates']['edge']:+.3f}"),
    ("F662", "B R, scribe", "0.157", f"{med(x['t448']['R'] for x in half['B']):.3f}"),
    ("F662", "B R, Voynich half 2", "0.137", f"{voy['B']['2']['t448']['R']:.3f}"),
    ("F662", "B edge and R in band", "5 and 5", f"{T['medians']['B']['edge_trait']} and {T['medians']['B']['R_trait']}"),
    ("F662", "B types, scribe", "2,586", f"{T['medians']['B']['types']:,.0f}"),
    ("F662", "B types, Voynich", "2,612", f"{voy['B']['2']['t448']['types']:,.0f}"),
    ("F662", "B split share, scribe", "33.1%", pct(T["medians"]["B"]["split"])),
    ("F662", "B split share, Voynich", "30.3%", pct(voy["B"]["2"]["split"])),
    ("F662", "B median misses", "1", f"{T['medians']['B']['misses']:g}"),
    ("F662", "A cell", "x 0.25, p_h 0.05", cell("A")),
    ("F662", "A half-2 edge per seed, range", "+0.173 to +0.191",
     f"{min(x['gates']['edge'] for x in half['A']):+.3f} to {max(x['gates']['edge'] for x in half['A']):+.3f}"),
    ("F662", "A edge excess, Voynich half 2", "+0.140", f"{voy['A']['2']['gates']['edge']:+.3f}"),
    ("F662", "A edge in band", "1", str(T["medians"]["A"]["edge_trait"])),
    ("F662", "A split share, scribe", "14.7%", pct(T["medians"]["A"]["split"])),
    ("F662", "A split share, Voynich", "25.3%", pct(voy["A"]["2"]["split"])),
    ("F662", "A median misses", "4", f"{T['medians']['A']['misses']:g}"),
    ("F662", "A best split share error", "29%", f"{best_a['off_split']:.0%}"),
    ("F662", "A cell tier", "none", T["chosen"]["A"]["tier"]),
    ("F662", "A cells x0 h.05, x.1 h.025, x.25 h.025 in band on 3/3", "yes",
     "yes" if {(0, .05), (.1, .025), (.25, .025)} <= set(in3) else "no"),
    ("F662", "A half words", "6,352 / 4,842", words["A"]),
    ("F662", "B half words", "10,953 / 12,043", words["B"]),
    ("F662", "traits differing between halves", "A wordmi, B drift",
     f"A {', '.join(C['differ']['A'])}, B {', '.join(C['differ']['B'])}"),
    ("F662", "scribe A split, full layout", "31%", f"{med(x['split'] for x in ver['A']):.0%}"),
    ("F662", "Voynich A split, whole", "33.2%", pct(voy["A"]["0"]["split"])),
    ("F662", "T581 B seed 910", "byte-identical", "byte-identical" if C["reproduced"] else "differs"),
    ("F662", "lowest reader", ">= 99.12%",
     ">= " + f"{int(min(x['recovered'] for x in [*G.values(), *V.values(), C['control']]) * 1e4) / 100:.2f}%"),
    ("reading.md", "A best split share error", "29.2% at x 0.5, p_h 0.05",
     f"{best_a['off_split']:.1%} at x {best_a['x']:g}, p_h {best_a['ph']:g}"),
    ("reading.md", "median misses of the three cells", "3", ", ".join(sorted({f"{c['misses']:g}" for c in under}))),
    ("reading.md", "split share error of the three cells", "48% to 69%",
     f"{min(c['off_split'] for c in under):.0%} to {max(c['off_split'] for c in under):.0%}"),
    ("reading.md", "scribe B split, full layout", "48%", f"{med(x['split'] for x in ver['B']):.0%}"),
    ("reading.md", "Voynich B split, whole", "41.2%", pct(voy["B"]["0"]["split"])),
    ("reading.md", "B h2 glyphs, scribe", "2.302", f"{med(x['gates']['h2g'] for x in half['B']):.3f}"),
    ("reading.md", "B h2 glyphs, Voynich", "2.079", f"{voy['B']['2']['gates']['h2g']:.3f}"),
]
table = lambda t: [ln for ln in t.splitlines() if re.match(r"\| [AB] \| (\d+|all) \|", ln)]
planned, made = table((OLD / "plan.md").read_text()), table(PAGES)

with (W / "results/t1087/compare.csv").open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["where", "what", "logged", "replayed", "same"])
    w.writerows([*c, "yes" if c[2] == c[3] else "NO"] for c in claims)

print("| File | Numbers | Result | sha256 (start) |\n|---|---:|---|---|")
for n, count, how, h in files: print(f"| `{n}` | {count if count == '' else format(count, ',')} | {how} | {h} |")
print("\n| Where | What | Logged | Replayed | Same |\n|---|---|---|---|---|")
for c in claims: print("| " + " | ".join(c) + f" | {'yes' if c[2] == c[3] else 'NO'} |")
print(f"\ngrid texts: {grid_same} of {len(grid)} byte-identical to 7b5f1af; {grid_new} replayed")
print(f"plan.md leaf table: {len(planned)} rows, {len(made)} replayed, {'identical' if planned == made else 'DIFFERS'}")
print(f"claims: {sum(c[2] == c[3] for c in claims)} of {len(claims)} same; JSON values differing: {len(diffs)}")
for d in diffs[:40]: print("diff", *d)
print(f"texts.sha256: {len(big)} files")
