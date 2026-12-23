"""T985: compare the T546 replay with results/t546 and finding F620. Usage: t985_compare.py"""
import json, statistics, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD, NEW = ROOT / "results/t546", ROOT / "results/t985/replay/t546"


def leaves(x, at=()):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, (*at, k))
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, (*at, i))
    else: yield at, x


def same(a, b): return "byte-identical" if a == b else "DIFFERS"


a, b = (dict(leaves(json.loads((d / "t546.json").read_text()))) for d in (OLD, NEW))
differ = sorted((k for k in a.keys() | b.keys() if a.get(k, "absent") != b.get(k, "absent")), key=str)
print("| File | Result |\n|---|---|")
print(f"| t546.json values | {len(a):,} logged, {len(b):,} replayed, {len(differ)} differ |")
for f in ("t546.json", "t546.md", "controls.md", "t546.svg"):
    print(f"| {f} | {same((OLD / f).read_bytes(), (NEW / f).read_bytes())} |")
texts = [p.relative_to(OLD) for p in sorted(OLD.rglob("*seed*"))]
ok = sum((OLD / p).read_bytes() == (NEW / p).read_bytes() for p in texts)
print(f"| verdict texts (lines and layout) | {ok} of {len(texts)} byte-identical |")
grid = subprocess.run(["git", "-C", ROOT, "ls-tree", "-r", "--name-only", "1b8a1d8", "results/t546/grid"],
                      capture_output=True, text=True, check=True).stdout.split()
ok = sum(subprocess.run(["git", "-C", ROOT, "show", f"1b8a1d8:{p}"], capture_output=True, check=True).stdout
         == (NEW / "grid" / Path(p).name).read_bytes() for p in grid)
made = len(list((NEW / "grid").iterdir()))
print(f"| fit-grid texts against 1b8a1d8 | {ok} of {len(grid)} byte-identical; {made} replayed |")
x, y = (sorted((d / f).read_text().splitlines()) for d, f in ((OLD, "run.log"), (NEW, "t546.log")))
print(f"| run.log | {len(x)} and {len(y)} lines; same lines when sorted: {x == y} |")
for k in differ[:40]: print(f"differ {k}: {a.get(k)!r} -> {b.get(k)!r}")

J = [json.loads((d / "t546.json").read_text()) for d in (OLD, NEW)]
P44 = json.loads((ROOT / "results/t544/t544.json").read_text())["runs"]


def numbers(r):
    V = r["voynich"]
    runs = lambda arm, L: [r["runs"][f"verdict|{arm}|{L}|{c[0]}|{c[1]}|{s}"]
                           for c in [r["arms"][arm]["chosen"]] for s in range(680, 685)]
    med = lambda xs, f: statistics.median(map(f, xs))
    pair = lambda arm, f, fm: " / ".join(fm.format(med(runs(arm, L), f)) for L in "BA")
    voy = lambda f, fm: " / ".join(fm.format(f(V[L])) for L in "BA")
    band = lambda arm, k: " / ".join(f"{sum(k not in x['misses'] for x in runs(arm, L))}/5" for L in "BA")
    old = lambda f, fm: " / ".join(fm.format(med([P44[f"verdict|{L}|0.85|0.1|{s}"] for s in range(660, 665)], f)) for L in "BA")
    end = lambda k: lambda y: y["pen"]["ends"][k + " final"] / y["pen"]["ends"][k]
    both = [x for arm in ("half", "cell") for L in "BA" for x in runs(arm, L)]
    half = [x for L in "BA" for x in runs("half", L)]
    s680 = runs("half", "B")[0]
    return [
        ("Verdict, half / cell", f"{r['arms']['half']['verdict']} / {r['arms']['cell']['verdict']}"),
        ("Chosen p_f, p_o, half; cell", f"{r['arms']['half']['chosen']}; {r['arms']['cell']['chosen']}"),
        ("Half split share B / A", pair("half", lambda y: y["split"], "{:.1%}")),
        ("Half singletons B / A", pair("half", lambda y: y["gates"]["single"], "{:.1%}")),
        ("Half types per 10k B / A", pair("half", lambda y: y["t448"]["types"], "{:,.0f}")),
        ("Voynich types per 10k B / A", voy(lambda v: v["t448"]["types"], "{:,.0f}")),
        ("T544 types per 10k B / A", old(lambda y: y["t448"]["types"], "{:,.0f}")),
        ("Half median misses B / A", pair("half", lambda y: len(y["misses"]), "{:g}")),
        ("Half edge B / A", pair("half", lambda y: y["gates"]["edge"], "{:.3f}")),
        ("Voynich edge B / A", voy(lambda v: v["gates"]["edge"], "{:.3f}")),
        ("Half R in band B / A", band("half", "R")),
        ("Half CV B / A", pair("half", lambda y: y["t448"]["CV"], "{:.3f}")),
        ("Voynich CV B / A", voy(lambda v: v["t448"]["CV"], "{:.3f}")),
        ("T544 CV B / A", old(lambda y: y["t448"]["CV"], "{:.3f}")),
        ("Half T529 ratio B / A", pair("half", lambda y: y["t529"]["ratio"], "{:.2f}")),
        ("Half word-pair MI B / A", pair("half", lambda y: y["t448"]["wordmi"], "{:.3f}")),
        ("Voynich word-pair MI B / A", voy(lambda v: v["t448"]["wordmi"], "{:.3f}")),
        ("Texts of 10 over 1.5 x Voynich word-pair MI, half",
         str(sum(x["t448"]["wordmi"] > 1.5 * V[L]["t448"]["wordmi"] for L in "BA" for x in runs("half", L)))),
        ("Half near-repeat in band B / A", band("half", "near")),
        ("Half types in band B / A", band("half", "types")),
        ("Cell split share B / A", pair("cell", lambda y: y["split"], "{:.1%}")),
        ("Cell median misses B / A", pair("cell", lambda y: len(y["misses"]), "{:g}")),
        ("Cell table entries ending in a final glyph B / A", pair("cell", end("end"), "{:.1%}")),
        ("Half prefix halves ending in a final glyph B / A", pair("half", end("prefix"), "{:.1%}")),
        ("Lowest reader, half", f"{min(x['recovered'] for x in half):.2%}"),
        ("Lowest reader, all 20", f"{min(x['recovered'] for x in both):.2%}"),
        ("B seed 680 half, misses", ", ".join(s680["misses"])),
        ("T539 control identical", str(r["control_t539"]["identical"])),
        ("T544 control identical B; A", "; ".join(str(r["control_t544"][L]["identical"]) for L in "BA")),
    ]


print("\n| Number (F620 and t546.md) | Logged | Replayed | Match |\n|---|---|---|---|")
for (n, x), (_, y) in zip(*map(numbers, J)):
    print(f"| {n} | {x} | {y} | {'yes' if x == y else 'NO'} |")
