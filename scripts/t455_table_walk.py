"""T455: composing at the pen from a written table of word parts. Plan and rules: results/t455/plan.md.
Usage: t455_table_walk.py REPO BIBLES WORK DL OUTDIR"""
import collections, json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import gates as G  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402

CORE = {"k", "t", "p", "f", "ckh", "cth", "cph", "cfh", "ch", "sh", "e"}
ROWS, SEEDS = 200, range(455, 460)
S_VALUES, MOVES = (.2, .4, .6, .8), ("step", "slide", "jump")
NUMERIC = [k for k in T4.KEYS if k != "drift"]


def parts(w):
    i = next((i for i, g in enumerate(w) if g in CORE), None)
    if i is None: return (), (), tuple(w)
    j = i
    while j < len(w) and w[j] in CORE: j += 1
    return tuple(w[:i]), tuple(w[i:j]), tuple(w[j:])


def column(counts):
    """ROWS rows shared out by token count (largest remainder), copies on consecutive rows."""
    n = sum(counts.values()); quota = {p: c * ROWS / n for p, c in counts.items()}
    k = {p: int(q) for p, q in quota.items()}
    for p in sorted(quota, key=lambda p: (k[p] - quota[p], p))[:ROWS - sum(k.values())]: k[p] += 1
    return [p for p in sorted(k) for _ in range(k[p])]


def table(words):
    return [column(collections.Counter(c)) for c in zip(*map(parts, words))]


def compose(tab, n, s, move, seed):
    rnd = random.Random(seed); row = [rnd.randrange(ROWS) for _ in tab]; out = []
    while len(out) < n:
        for i in range(len(tab)):
            if rnd.random() < s: continue
            if move == "jump": row[i] = rnd.randrange(ROWS)
            else: row[i] = (row[i] + rnd.choice((-1, 1)) * (1 if move == "step" else rnd.randint(1, 10))) % ROWS
        w = sum((c[r] for c, r in zip(tab, row)), ())
        if w: out.append(w)
    return out


def legal(tab, words):
    P, C, S = map(set, tab)
    return all(any(w[:i] in P and w[i:j] in C and w[j:] in S for i in range(len(w) + 1) for j in range(i, len(w) + 1))
               for w in set(words))


def pour(stream, V):
    sk = SC.skeleton(V); return SC.wrap_into(stream, sk, SC.mean_len(stream[:20000]) / SC.mean_len(SC.words(V)))


def flat(T):
    return [ln for pg in T for para in pg for ln in para]


def save(T, path):
    path.write_text("".join(json.dumps([list(w) for w in ln]) + "\n" for ln in flat(T)))


def distance(r, t):
    d = [abs(r[k] - t[k]) / max(.25 * abs(t[k]), SC.FLOOR[k]) for k in NUMERIC]
    return statistics.mean(x if x == x else 100 for x in d)


def run(tab, V, target, s, move, seed):
    ws = compose(tab, sum(n for sk in SC.skeleton(V) for n, _ in sk), s, move, seed)
    T = pour(ws, V); r = T4.measures(T, T4.SEED)
    return dict(T=T, r=r, miss=T4.misses(r, target), dist=distance(r, target), legal=legal(tab, ws))


def summary(runs):
    n = [len(x["miss"]) for x in runs]
    return dict(median=statistics.median(n), mean=statistics.mean(n), dist=statistics.mean(x["dist"] for x in runs),
                seeds=n, legal=all(x["legal"] for x in runs),
                near=[x["r"]["near"] for x in runs], missed=collections.Counter(k for x in runs for k in x["miss"]))


def trait_table(cols, target):
    out = ["| Trait | " + " | ".join(n for n, _ in cols) + " |", "|---|" + "---:|" * len(cols)]
    for k in T4.KEYS:
        out.append(f"| {SC.LABEL[k]} | " + " | ".join(
            T4.fmt(k, r[k]) + ("" if r is target else (" ✓" if SC.match(k, r[k], target[k]) else " ✗")) for _, r in cols) + " |")
    out.append("| Traits missed (of 12) | " + " | ".join("-" if r is target else str(len(T4.misses(r, target))) for _, r in cols) + " |")
    return out


def name(L, s, move):
    return f"{L}_s{int(s * 10):02d}_{move}"


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    V = {L: SC.structure(L) for L in "AB"}; TV = {L: T4.measures(V[L], T4.SEED) for L in "AB"}
    tab = {L: table(SC.words(V[L])) for L in "AB"}
    md = ["## T455: composing at the pen from a table of word parts", "", "Sheet: " + "; ".join(
        f"{L}: prefix {len(set(c[0]))}, core {len(set(c[1]))}, suffix {len(set(c[2]))} distinct parts on {ROWS} rows each"
        for L, c in tab.items()) + ".", "", "### Controls", ""]

    def emit(*lines):
        md.extend(lines); print("\n".join(lines), flush=True)

    print("\n".join(md), flush=True)
    timm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    TM = {L: T4.measures(pour(timm, V[L]), T4.SEED) for L in "AB"}
    tm = {L: len(T4.misses(TM[L], TV[L])) for L in "AB"}; harness = tm == {"A": 7, "B": 4}
    emit(f"- Harness: Timm misses {tm['A']} in A and {tm['B']} in B (T448: 7 and 4): {'pass' if harness else 'FAIL'}")
    zero = {}
    for L in "AB":
        runs = [run(tab[L], V[L], TV[L], 0, "jump", seed) for seed in SEEDS]; zero[L] = dict(summary(runs), r=runs[0]["r"])
        save(runs[0]["T"], out / f"{name(L, 0, 'jump')}.lines.jsonl")
        hits = sum("near" not in x["miss"] for x in runs)
        emit(f"- s = 0, {L}: near-repeat excess {', '.join(f'{v:+.1%}' for v in zero[L]['near'])} (Voynich {TV[L]['near']:+.1%}); "
             f"matches in {hits} of {len(runs)} seeds; median traits missed {zero[L]['median']}")
    legal_ok = zero["A"]["legal"] and zero["B"]["legal"]
    emit(f"- Legality, s = 0 runs: every word is on the sheet: {legal_ok}")
    if not (harness and legal_ok):
        emit("", "Verdict: control-failed"); (out / "t455.md").write_text("\n".join(md) + "\n"); sys.exit()

    grid, first = {}, {}
    for s in S_VALUES:
        for move in MOVES:
            runs = [run(tab["A"], V["A"], TV["A"], s, move, seed) for seed in SEEDS]
            grid[s, move] = summary(runs); first[s, move] = runs[0]["r"]
            save(runs[0]["T"], out / f"{name('A', s, move)}.lines.jsonl")
            print("A", s, move, grid[s, move]["seeds"], file=sys.stderr, flush=True)
    best = min(grid, key=lambda k: (grid[k]["median"], grid[k]["mean"], grid[k]["dist"]))
    s, move = best
    runs = [run(tab["B"], V["B"], TV["B"], s, move, seed) for seed in SEEDS]; held = summary(runs)
    for seed, x in zip(SEEDS, runs): save(x["T"], out / f"{name('B', s, move)}{'' if seed == SEEDS[0] else f'_seed{seed}'}.lines.jsonl")
    legal_ok = held["legal"] and all(g["legal"] for g in grid.values())
    verdict = ("control-failed" if not legal_ok else "favored" if held["median"] <= 3 else
               "refuted" if held["median"] >= 8 else "undecided")

    emit("", f"Legality, all runs: {legal_ok}", "", "### Grid on A (traits missed of 12, 5 seeds)", "",
         "| s | Move | Seeds 455-459 | Median | Mean | Mean distance (bands) | Near-repeat excess |", "|---:|---|---|---:|---:|---:|---:|")
    for (a, m), g in grid.items():
        emit(f"| {a} | {m} | {' '.join(map(str, g['seeds']))} | {g['median']} | {g['mean']:.1f} | {g['dist']:.2f} | {statistics.mean(g['near']):+.1%} |")
    emit("", f"Chosen on A: s = {s}, {move}.", "", "### Chosen setting, seed 455, against Timm", "", "Layout A:", "")
    emit(*trait_table([("Voynich A", TV["A"]), ("Table walk", first[best]), ("s = 0", zero["A"]["r"]), ("Timm", TM["A"])], TV["A"]))
    emit("", "Layout B (held out):", "")
    emit(*trait_table([("Voynich B", TV["B"]), ("Table walk", runs[0]["r"]), ("s = 0", zero["B"]["r"]), ("Timm", TM["B"])], TV["B"]))
    emit("", f"Held-out B, misses over seeds 455-459: {' '.join(map(str, held['seeds']))}; median {held['median']}.",
         "Times each trait is missed in B (of 5): " + ", ".join(f"{SC.LABEL[k]} {v}" for k, v in held["missed"].most_common()) + ".")

    emit("", "### Gates (descriptive, equal token counts, seed 455)", "",
         "| Text | Tokens | Edge MI (bits) | Edge excess (bits) | Singleton share | h2 (bits) |", "|---|---:|---:|---:|---:|---:|")
    gen = {"A": flat(pour(compose(tab["A"], sum(n for sk in SC.skeleton(V["A"]) for n, _ in sk), s, move, SEEDS[0]), V["A"])),
           "B": flat(runs[0]["T"])}
    gates = {}
    for L in "AB":
        vl = flat(V[L]); n = min(sum(map(len, vl)), sum(map(len, gen[L])))
        for label, lines in ((f"Voynich {L}", vl), (f"Table walk {L}", gen[L])):
            c = G.first(lines, n)
            gates[label] = dict(tokens=n, edge=G.edge_mi(c), excess=G.edge_excess(c), singles=G.singleton_share(c), h2=G.h2(c))
            g = gates[label]
            emit(f"| {label} | {n:,} | {g['edge']:.3f} | {g['excess']:.3f} | {g['singles']:.3f} | {g['h2']:.3f} |")
    emit("", f"Verdict: {verdict}")
    (out / "t455.md").write_text("\n".join(md) + "\n")
    json.dump(dict(voynich=TV, timm=TM, zero=zero, grid={name("A", a, m): g for (a, m), g in grid.items()},
                   chosen=dict(s=s, move=move), heldout=held, heldout_traits=[x["r"] for x in runs], gates=gates, verdict=verdict),
              open(out / "t455.json", "w"), indent=1)
