"""Compare the T580 replay with the logged files and row F650.
Usage (from the worktree root): python3 -P -s -B scripts/t983_compare.py"""
import csv, hashlib, json, re, statistics, subprocess
from pathlib import Path

old, out = Path("results/t580"), Path("results/t983")
new = out / "replay/t580"
med = statistics.median

print("## texts")
sums, same = [], {}
for p in sorted(new.rglob("*")):
    f = p.relative_to(new).as_posix()
    if not f.endswith((".lines.jsonl", ".layout.json")): continue
    a = p.read_bytes()
    k = "grid" if f.startswith("grid/") else "verdict"
    b = subprocess.check_output(["git", "show", f"a76fcb1:results/t580/{f}"]) if k == "grid" else (old / f).read_bytes()
    n = same.setdefault(k, [0, 0]); n[0] += a == b; n[1] += 1
    sums.append(f"{hashlib.sha256(a).hexdigest()}  {f}")
(out / "texts.sha256").write_text("\n".join(sums) + "\n")
print(same, "(identical, compared)")


def leaves(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{p}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, f"{p}/{i}")
    else: yield p, x


print("## files")
for f in ("controls.json", "controls.md", "grid.json", "verdict.json", "t580.json", "t580.md", "t580.svg", "run.log"):
    a, b = (new / f).read_text(), (old / f).read_text()
    line = f"{f}: {'identical' if a == b else 'differs'}"
    if a != b and sorted(a.split("\n")) == sorted(b.split("\n")): line += ", sorted lines identical"
    if f.endswith(".json"):
        J, K = dict(leaves(json.loads(b))), dict(leaves(json.loads(a)))
        diff = sorted(k for k in J.keys() | K.keys() if J.get(k, "missing") != K.get(k, "missing"))
        line += f"; leaves {len(J)} logged, {len(K)} replayed, {len(diff)} differing {diff[:5]}"
    print(line)

NUM = re.compile(r"[+-]?(?:\d[\d,]*(?:\.\d+)?|\.\d+)%?")
A, B = (old / "t580.md").read_text().split("\n"), (new / "t580.md").read_text().split("\n")
assert len(A) == len(B)
rows, head = [], ""
for i, (a, b) in enumerate(zip(A, B), 1):
    if a.startswith("## Reading"): break
    if a.startswith("#"): head = a.lstrip("# ")
    x, y = NUM.findall(a), NUM.findall(b)
    assert len(x) == len(y), i
    label = a.split("|")[1].strip() if a.startswith("|") else a[:40]
    rows += [(i, head, label, j, u, v, "yes" if u == v else "NO") for j, (u, v) in enumerate(zip(x, y), 1)]
with open(out / "numbers.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(("t580.md line", "section", "row", "number in row", "logged", "replayed", "match")); w.writerows(rows)
print("t580.md numbers above Reading", len(rows), "differing", sum(r[-1] == "NO" for r in rows))

print("## F650 and Reading, computed from the replayed json")
R = json.loads((new / "t580.json").read_text()); V = R["voynich"]
G, W = json.loads((new / "grid.json").read_text()), json.loads((new / "verdict.json").read_text())
G9 = json.loads(Path("results/t579/grid.json").read_text())
ver = {L: [W[f"x025_h050_{L}_seed{s}"] for s in range(900, 905)] for L in "BA"}
B, A_, c5 = R["medians"]["B"], R["medians"]["A"], R["cells"]["0.5|0.05"]
m = lambda xs, f: med(map(f, xs))
p = lambda v, d=1: f"{100 * v:.{d}f}%"
s = lambda v: f"{v:+.3f}".replace("0.", ".", 1)
one = lambda x: x["gates"]["single"]
fit = [m([G9[f"k2_h050_B_seed{i}"] for i in (480, 481, 482)], one)]
fit += [m([G[f"x{x:03d}_h050_B_seed{i}"] for i in (480, 481, 482)], one) for x in (10, 25, 50)]
fit += [m([G9[f"k3_h050_B_seed{i}"] for i in (480, 481, 482)], one)]
half = lambda k: med(x["pen"]["half_units"].get(k, 0) / sum(x["pen"]["half_units"].values()) for x in ver["B"])
texts = list(G.values()) + list(W.values())
ctl = json.loads((new / "controls.json").read_text())["rows"]
F = [
    ("chosen cell x, p_h", "x .25, p_h .05", f"x {str(R['chosen']['x'])[1:]}, p_h {str(R['chosen']['ph'])[1:].ljust(3, '0')}"),
    ("verdict word", "undecided", R["verdict"]),
    ("B edge excess / Voynich B", "+.236 / +.250", f"{s(B['edge'])} / {s(V['B']['gates']['edge'])}"),
    ("B R in band", "5/5", f"{B['R_trait']}/5"),
    ("B types / Voynich B", "2,357 / 2,307", f"{B['types']:,.0f} / {V['B']['t448']['types']:,.0f}"),
    ("B length CV / Voynich B", ".360 / .354", f"{m(ver['B'], lambda x: x['t448']['CV']):.3f} / {V['B']['t448']['CV']:.3f}".replace("0.", ".")),
    ("B split share / Voynich B", "48.6% / 41.2%", f"{p(B['split'])} / {p(V['B']['split'])}"),
    ("B one-off words / Voynich B", "55.7% / 67.9%", f"{p(B['singletons'])} / {p(V['B']['gates']['single'])}"),
    ("verdict texts missing halves", "10 of 10", f"{sum('halves' in x['misses'] for v in ver.values() for x in v)} of 10"),
    ("A edge excess / Voynich A", "+.192 / +.138", f"{s(A_['edge'])} / {s(V['A']['gates']['edge'])}"),
    ("A edge, R in band", "0/5, 0/5", f"{A_['edge_trait']}/5, {A_['R_trait']}/5"),
    ("A types low by", "19%", p(1 - A_['types'] / V['A']['t448']['types'], 0)),
    ("B fit one-off at x 0, .1, .25, .5, 1 (ends from logged T579)", "47, 50, 55, 61, 67%", ", ".join(f"{100 * v:.0f}" for v in fit) + "%"),
    ("B written words with 1/2/3 half-units", "6.9/90.4/2.8%", "/".join(f"{100 * half(k):.1f}" for k in "123") + "%"),
    ("verdict median misses B, A", "2, 5", f"{B['misses']:g}, {A_['misses']:g}"),
    ("x .5 p_h .05 off: types, singletons, edge, split", "9.7%, 10.1%, 6.7%, 21.5%",
     ", ".join(p(c5[k]) for k in ("off_types", "off_singletons", "off_edge", "off_split"))),
    ("x .5 p_h .05 eligible", "no", "yes" if c5["eligible"] else "no"),
    ("control texts byte-identical to T579 (x 0: 1, x 1: 2)", "3 of 3", f"{sum(all(r['identical']) for r in ctl)} of {len(ctl)}"),
    ("lowest reader share, to one decimal (>=)", "99.1%", p(min(x["recovered"] for x in texts + ctl))),
    ("B seed 900 misses", "wordmi, halves", ", ".join(ver["B"][0]["misses"])),
]
with open(out / "f650.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(("number", "logged", "replayed", "match"))
    for r in F: w.writerow((*r, "yes" if r[1] == r[2] else "NO"))
print((out / "f650.csv").read_text())
print("fit texts at x .25 p_h .05 missing halves:", ["halves" in G[f"x025_h050_B_seed{i}"]["misses"] for i in (480, 481, 482)])
T9 = json.loads(Path("results/t579/t579.json").read_text())
print("Reading, T579 cap 2 verdict (logged):", {L: (T9["medians"][L]["edge_trait"], T9["medians"][L]["edge"], T9["medians"][L]["split"]) for L in "BA"})
