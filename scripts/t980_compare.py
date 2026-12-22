"""Compare the T544 replay with the committed T544 results. Usage: t980_compare.py, from the worktree root."""
import collections, json, re, statistics, subprocess
from pathlib import Path

old, new = Path("results/t544"), Path("results/t980/replay/t544")


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{path}/{k}")
    elif isinstance(x, list):
        for k, v in enumerate(x): yield from leaves(v, f"{path}/{k}")
    else: yield path, x


load = lambda d: json.loads((d / "t544.json").read_text())
O, N = load(old), load(new)
a, b = dict(leaves(O)), dict(leaves(N))
diff = [k for k in a.keys() | b.keys() if a.get(k, "missing") != b.get(k, "missing")]
print(f"t544.json: {len(a)} logged, {len(b)} replayed, {len(diff)} differ")
for k in sorted(diff)[:20]: print("  ", k, a.get(k), b.get(k))

for name in ("controls.md", "t544.md", "t544.svg"):
    x, y = (old / name).read_text().splitlines(), (new / name).read_text().splitlines()
    d = sum((collections.Counter(x) - collections.Counter(y)).values())
    print(f"{name}: {'byte-identical' if (old / name).read_bytes() == (new / name).read_bytes() else f'{d} of {len(x)} lines differ'}")

x, y = ((d / "run.log").read_text().splitlines() for d in (old, new))
canon = lambda ls: collections.Counter(ls)
print(f"run.log: {len(x)} logged lines, {len(y)} replayed, {sum((canon(x) - canon(y)).values())} without an equal line")
for line in (canon(x) - canon(y)): print("   -", line[:200])
for line in (canon(y) - canon(x)): print("   +", line[:200])

texts = sorted(p.name for p in old.glob("*seed*"))
print("verdict texts and layouts:", sum((old / n).read_bytes() == (new / n).read_bytes() for n in texts), "of", len(texts), "identical")
grid = sorted(p.name for p in (new / "grid").iterdir())
same = sum(subprocess.run(["git", "show", f"92114a7:results/t544/grid/{n}"], capture_output=True, check=True).stdout
           == (new / "grid" / n).read_bytes() for n in grid)
print("grid texts and layouts (commit 92114a7):", same, "of", len(grid), "identical")

med = statistics.median
runs = {L: [N["runs"][f"verdict|{L}|0.85|0.1|{s}"] for s in range(660, 665)] for L in "BA"}
V, C = N["voynich"], N["checks"]
pair = lambda f, fm: " / ".join(fm.format(f(L)) for L in "BA")
five = lambda f: lambda L: med(f(r) for r in runs[L])
four = [r["pen"]["four or more"] for r in runs["B"]], [r["pen"]["four or more"] for r in runs["A"]]
t539 = json.load(open("results/t539/t539.json"))["runs"]
rows = [
    ("verdict", "undecided", N["verdict"]),
    ("fit cell p_w / p_h", ".85 / .1", "{} / {}".format(*(f"{v:g}".lstrip("0") for v in N["chosen"]))),
    ("split share B / A", "42.5 / 31.0%", pair(lambda L: 100 * C[L]["split"], "{:.1f}") + "%"),
    ("Voynich split share B / A", "41.2 / 33.2%", pair(lambda L: 100 * V[L]["split"], "{:.1f}") + "%"),
    ("singletons B / A", "72.5 / 74.0%", pair(lambda L: 100 * C[L]["single"], "{:.1f}") + "%"),
    ("Voynich singletons B / A", "67.9 / 68.8%", pair(lambda L: 100 * V[L]["gates"]["single"], "{:.1f}") + "%"),
    ("types per 10k B / A", "3,585 / 3,682", pair(five(lambda r: r["t448"]["types"]), "{:,.0f}")),
    ("Voynich types per 10k B / A", "2,307 / 2,966", pair(lambda L: V[L]["t448"]["types"], "{:,.0f}")),
    ("word-length CV B (Voynich)", ".52 (.35)", f"{five(lambda r: r['t448']['CV'])('B'):.3f} ({V['B']['t448']['CV']:.3f})"),
    ("median misses B / A", "4 / 4", pair(lambda L: C[L]["misses"], "{:g}")),
    ("T529 ratio B / A", ".71 / .71", pair(lambda L: C[L]["ratio"], "{:.2f}")),
    ("Voynich T529 ratio A / B", ".95 / 1.09", " / ".join(f"{V[L]['t529']['ratio']:.2f}" for L in "AB")),
    ("regular-join share B / A", "5.0 / 5.5%", pair(lambda L: 100 * C[L]["join"], "{:.1f}") + "%"),
    ("Voynich regular-join share B / A", "6.8 / 8.2%", pair(lambda L: 100 * V[L]["join"], "{:.1f}") + "%"),
    ("lowest reader, verdict texts", "99.13%", f"{min(r['recovered'] for L in 'BA' for r in runs[L]):.2%}"),
    ("edge excess B / A", ".344 / .244", pair(five(lambda r: r["gates"]["edge"]), "{:.3f}")),
    ("Voynich edge excess B / A", ".250 / .138", pair(lambda L: V[L]["gates"]["edge"], "{:.3f}")),
    ("h2 chars B / A", "2.343 / 2.302", pair(five(lambda r: r["gates"]["h2c"]), "{:.3f}")),
    ("Voynich h2 chars B / A", "1.996 / 2.143", pair(lambda L: V[L]["gates"]["h2c"], "{:.3f}")),
    ("p_w 1, p_h 0 = T539 B seed 630 (lines, layout)", "identical", "identical" if all(N["reproduced"]) else "differ"),
    ("reader on the control text", "99.70%", f"{N['control_reader']['new']:.2%}"),
    ("written words with 4+ half-units (notes)", "4.6%", " / ".join(f"{100 * med(v):.1f}%" for v in four)),
    ("T539 split share B / A (t544.md)", "10.3 / 5.9%", " / ".join(f"{100 * med(t539[f'{L}|{s}']['split'] for s in range(630, 635)):.1f}" for L in "BA") + "%"),
    ("T539 singletons B / A (t544.md)", "51.6 / 58.4%", " / ".join(f"{100 * med(t539[f'{L}|{s}']['gates']['single'] for s in range(630, 635)):.1f}" for L in "BA") + "%"),
    ("T539 median misses B / A (t544.md)", "1 / 3", " / ".join(f"{med(len(t539[f'{L}|{s}']['misses']) for s in range(630, 635)):g}" for L in "BA")),
]
print("\n| Number (F616 unless noted) | Logged | Replayed |\n|---|---|---|")
for r in rows: print("| " + " | ".join(r) + " |")
