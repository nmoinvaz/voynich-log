"""Compare the replay with results/t543 and finding F614. Run from the worktree root.
Usage: t971_compare.py > table.md"""
import json, statistics
from pathlib import Path

OLD, NEW = Path("results/t543"), Path("results/t971/replay/t543")
med = statistics.median
o, n = (json.loads((p / "t543.json").read_text()) for p in (OLD, NEW))


def leaves(x, path=""):
    if isinstance(x, (dict, list)):
        for k, v in (x.items() if isinstance(x, dict) else enumerate(x)): yield from leaves(v, f"{path}/{k}")
    else: yield path, x


a, b = dict(leaves(o)), dict(leaves(n))
diff = [k for k in a.keys() | b.keys() if a.get(k) != b.get(k)]
print("| File | Result |\n|---|---|")
print(f"| t543.json values | {len(a):,} logged, {len(b):,} replayed, {len(diff)} differ |")
for f in sorted(p.name for p in OLD.iterdir() if p.name not in ("plan.md", "t543.log")):
    g = NEW / f
    same = g.exists() and g.read_bytes() == (OLD / f).read_bytes()
    note = "byte-identical" if same else "bytes differ"
    if not same and f == "t543.json" and not diff: note += ", key order only (jobs finished in another order)"
    print(f"| {f} | {note} |")
lo, ln = ((p / "t543.log").read_text().splitlines() for p in (OLD, NEW))
print(f"| t543.log | {len(lo)} and {len(ln)} lines; same lines when sorted: {sorted(lo) == sorted(ln)} |")


def f614(R):
    V, runs = R["voynich"], R["runs"]
    T533 = json.loads(Path("results/t533/t533.json").read_text())["verdict_runs"]
    get = lambda t, L: [runs[f"{t}|{L}|{s}"] for s in range(650, 655)]
    lat = lambda L: [T533[f"{L}|0.4|{s}"] for s in range(600, 605)]
    N = ("italian", "pliny20")
    pair = lambda f, L, fmt: " / ".join(format(med(map(f, get(t, L))), fmt) for t in N)
    count = lambda t, L, k: sum(k in x["misses"] for x in get(t, L))
    rec = [x["recovered"] for x in runs.values()]
    yield "Verdict", R["verdict"]
    for t in N:
        for L in "BA":
            m = [len(x["misses"]) for x in get(t, L)]
            yield f"{t} {L} misses per seed; median", f"{','.join(map(str, m))}; {med(m):g}"
    yield "Reader, lowest and highest of 20", f"{min(rec):.2%}, {max(rec):.2%}"
    for L in "BA":
        yield f"Split share {L}, medians It / Pl; Voynich", f"{pair(lambda x: x['split'], L, '.1%')}; {V[L]['split']:.1%}"
        yield f"Near-repeat {L}, medians It / Pl; Voynich", f"{pair(lambda x: x['near'], L, '+.1%')}; {V[L]['near']:+.1%}"
        yield f"Seeds missing near-repeats {L}, It / Pl", f"{count('italian', L, 'near')} / {count('pliny20', L, 'near')}"
        yield f"Seeds missing word types {L}, It / Pl", f"{count('italian', L, 'types')} / {count('pliny20', L, 'types')}"
    yield "Seeds missing word-pair MI B, It / Pl", f"{count('italian', 'B', 'wordmi')} / {count('pliny20', 'B', 'wordmi')}"
    yield "Seeds missing word types, T533 Latin B / A", " / ".join(str(sum("types" in x["misses"] for x in lat(L))) for L in "BA")
    yield "T533 Latin A near-repeat median", f"{med(x['near'] for x in lat('A')):+.1%}"
    yield "A slot-regular type share, medians It / Pl; Voynich", f"{pair(lambda x: x['slot']['typ_R'], 'A', '.1f')}; {V['A']['slot']['typ_R']:.1f}"
    for L in "BA":
        yield f"h2 chars {L}, medians It / Pl; Voynich", f"{pair(lambda x: x['gates']['h2c'], L, '.3f')}; {V[L]['gates']['h2c']:.3f}"
    yield "Reader model words, Italian / Pliny held out", f"{R['model_words']['Italian']:,} / {R['model_words']['Pliny held out']:,}"
    yield "Latin seed 600 lines and layout, B and A", str(R["reproduced"])
    yield "T518 controls pass", str(R["slot_controls"])
    yield "Texts failing the reader or table checks", str(R["bad"])


print("\n| F614 and t543.md number | Logged | Replayed | Match |\n|---|---|---|---|")
for (k, x), (_, y) in zip(f614(o), f614(n)):
    print(f"| {k} | {x} | {y} | {'yes' if x == y else 'NO'} |")
