"""Compare the T541 replay with the committed T541 results. Usage: t1001_compare.py, from the worktree root."""
import collections, json, statistics, subprocess
from pathlib import Path

old, new = Path("results/t541"), Path("results/t1001/replay/t541")


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{path}/{k}")
    elif isinstance(x, list):
        for k, v in enumerate(x): yield from leaves(v, f"{path}/{k}")
    else: yield path, x


load = lambda d: json.loads((d / "t541.json").read_text())
O, N = load(old), load(new)
a, b = dict(leaves(O)), dict(leaves(N))
diff = [k for k in a.keys() | b.keys() if a.get(k, "missing") != b.get(k, "missing")]
print(f"t541.json: {len(a)} logged, {len(b)} replayed, {len(diff)} differ")
for k in sorted(diff)[:20]: print("  ", k, a.get(k), b.get(k))

for name in ("controls.md", "t541.md", "t541.svg"):
    x, y = (old / name).read_text(), (new / name).read_text()
    note = ""
    if name == "t541.md": x, note = x.split("\n## Exploratory")[0].rstrip("\n") + "\n", " (without the Exploratory section)"
    d = sum((collections.Counter(x.splitlines()) - collections.Counter(y.splitlines())).values())
    print(f"{name}{note}: {'byte-identical' if x == y else f'{d} of {len(x.splitlines())} lines differ'}")

hand = (old / "t541.md").read_text().split("\n## Exploratory")[1]
table = lambda t: [ln for ln in t.splitlines() if ln.startswith("|")]
pairs = Path("results/t1001/pairs.txt").read_text()
print(f"Exploratory table: {len(table(hand))} logged lines, {'identical' if table(hand) == table(pairs) else 'DIFFER'}")

x, y = ((d / "run.log").read_text().splitlines() for d in (old, new))
cx, cy = collections.Counter(x), collections.Counter(y)
print(f"run.log: {len(x)} logged lines, {len(y)} replayed, {sum((cx - cy).values())} without an equal line")
for line in cx - cy: print("   -", line[:200])
for line in cy - cx: print("   +", line[:200])

texts = sorted(p.name for p in old.glob("*seed*"))
print("verdict texts and layouts:", sum((old / n).read_bytes() == (new / n).read_bytes() for n in texts), "of", len(texts), "identical")
grid = sorted(p.name for p in (new / "grid").iterdir())
same = sum(subprocess.run(["git", "show", f"282f0f6:results/t541/grid/{n}"], capture_output=True, check=True).stdout
           == (new / "grid" / n).read_bytes() for n in grid)
print("grid texts and layouts (commit 282f0f6):", same, "of", len(grid), "identical")

med = statistics.median
V, C = N["voynich"], N["checks"]
runs = {L: [N["runs"][f"verdict|{L}|0.25|{s}"] for s in range(640, 645)] for L in "BA"}
pair = lambda f: " / ".join(f(L) for L in "BA")
join = {(ln.split("|")[1].strip(), ln.split("|")[2].strip()): ln.split("|")[3].strip() for ln in table(pairs)[2:]}
eligible = lambda L: 100 * med(r["joins"]["eligible"] / r["joins"]["drawn"] for r in runs[L])
split_types = lambda m: f"{round(V['B']['t529']['n_' + m] * V['B']['t529']['split_' + m] / 100)}"
rows = [
    ("verdict", "refuted", N["verdict"]),
    ("chosen f", ".25", f"{N['chosen']:g}".lstrip("0")),
    ("eligible cipher pairs B / A", "about 1.2%", pair(lambda L: f"{eligible(L):.2f}") + "%"),
    ("Voynich regular-join share B / A", "6.8 / 8.2%", " / ".join(join["Voynich", L] for L in "BA")),
    ("split share B / A", "8.8 / 6.0%", pair(lambda L: f"{100 * C[L]['split']:.1f}") + "%"),
    ("Voynich split share B / A", "41.2 / 33.2%", pair(lambda L: f"{100 * V[L]['split']:.1f}") + "%"),
    ("singletons B / A", "51.7 / 58.6%", pair(lambda L: f"{100 * C[L]['single']:.1f}") + "%"),
    ("median misses B / A", "1 / 3", pair(lambda L: f"{C[L]['misses']:g}")),
    ("T529 ratio B / A", ".40 / .35", pair(lambda L: f"{C[L]['ratio']:.2f}".lstrip("0"))),
    ("lowest reader, verdict texts", ">= 99.29%", f"{min(r['recovered'] for L in 'BA' for r in runs[L]):.2%}"),
    ("B grid split at f .08/.15/.25", "9.5 / 8.5 / 10.0%", " / ".join(f"{100 * N['fit_split'][f]:.1f}" for f in ("0.08", "0.15", "0.25")) + "%"),
    ("join test off = T535 B seed 610 (lines, layout)", "identical", "identical" if all(N["reproduced"]) else "differ"),
    ("T518 controls", "pass", "pass" if N["slot_controls"] else "fail"),
    ("Voynich T529 ratio A / B", ".95 / 1.09", " / ".join(f"{V[L]['t529']['ratio']:.2f}".lstrip("0") for L in "AB")),
    ("B seed 640 misses", "[wordmi]", "[" + ", ".join(N["runs"]["verdict|B|0.25|640"]["misses"]) + "]"),
    ("Voynich B split types, irregular / regular", "854 / 475", split_types("I") + " / " + split_types("R")),
]
print("\n| Number (F613) | Logged | Replayed |\n|---|---|---|")
for r in rows: print("| " + " | ".join(r) + " |")
