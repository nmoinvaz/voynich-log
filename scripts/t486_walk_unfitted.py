"""T486: the T467 table walk with a junction chart drawn up in advance. Plan and rules: results/t486/plan.md.
Usage: t486_walk_unfitted.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import scorecard as SC  # noqa: E402
import gates as G  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402
import t455_table_walk as TW  # noqa: E402
import t467_walk_junction as W  # noqa: E402

SEEDS = TW.SEEDS
CHART_SEEDS = {f"r{i}": 4860 + i for i in range(1, 6)}
NAMES = ["abc", *CHART_SEEDS]
J_VALUES, S_VALUES, MOVES = (.25, .5, 1.0), (.2, .4, .6), ("jump", "slide")
CHARTS = {}


def unfitted(tab, name):
    """Each ending glyph gets the prefix rows of one head; no junction counts are read."""
    P, C, S = tab
    ends = {s[-1] for s in S if s}
    if () in S: ends |= {c[-1] for c in C if c}
    heads = sorted({p[0] if p else "" for p in P})
    pick = {g: heads[k % len(heads)] if name == "abc" else random.Random(f"t486-{CHART_SEEDS[name]}-{g}").choice(heads)
            for k, g in enumerate(sorted(ends))}
    rows = {g: [r for r, p in enumerate(P) if (p[0] if p else "") == h] for g, h in pick.items()}
    return rows, {g: (h or "empty", len(rows[g])) for g, h in pick.items()}


def run(job):
    """job: (chart, section, j, s, move, seed)."""
    chart, L, j, s, move, seed = job
    W.LINK[L] = CHARTS[L][chart]
    return W.run((L, s, move, j, False, seed))


def dumps(T):
    return "".join(json.dumps([list(w) for w in ln]) + "\n" for ln in TW.flat(T))


def stem(chart, j, s, move):
    return f"{chart}_j{int(j * 100):03d}_s{int(s * 10):02d}_{move}"


def filename(chart, j, s, move, L, seed):
    return f"{stem(chart, j, s, move)}_{L}" + ("" if seed == SEEDS[0] else f"_seed{seed}") + ".lines.jsonl"


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    for L in "AB":
        W.V[L] = SC.structure(L); W.TV[L] = T4.measures(W.V[L], T4.SEED); W.TAB[L] = TW.table(SC.words(W.V[L]))
        CHARTS[L] = {n: unfitted(W.TAB[L], n) for n in NAMES}
        CHARTS[L]["fitted"] = W.chart(W.V[L], W.TAB[L][0])
    E = {L: G.edge_excess(TW.flat(W.V[L])) for L in "AB"}
    old_dir = out.parent / "t467"; old = json.load(open(old_dir / "t467.json"))
    pool = multiprocessing.get_context("fork").Pool(2)
    md = ["## T486: the table walk with a junction chart drawn up in advance", ""]

    def emit(*lines):
        md.extend(lines); print("\n".join(lines), flush=True)

    def write():
        (out / "t486.md").write_text("\n".join(md) + "\n")

    def five(chart, L, j, s, move):
        runs = pool.map(run, [(chart, L, j, s, move, seed) for seed in SEEDS], chunksize=1)
        print(chart, L, j, s, move, [len(x["miss"]) for x in runs], file=sys.stderr, flush=True)
        return runs

    def close(e, L):
        return abs(e - E[L]) / E[L]

    print(md[0])
    emit("", "### Charts (ending glyph -> prefix head, rows of 200)", "")
    for L in "AB":
        for n in NAMES:
            emit(f"- {L} {n}: " + "; ".join(f"{g} -> {h} ({k})" for g, (h, k) in sorted(CHARTS[L][n][1].items())))

    emit("", "### Controls", "")
    ch = old["chosen"]; ok, ctrl_legal = True, True
    for L in "AB":
        runs = five("fitted", L, ch["j"], ch["s"], ch["move"])
        got = [len(x["miss"]) for x in runs]
        want = old["grid"][W.name("A", ch["s"], ch["move"], ch["j"])]["seeds"] if L == "A" else old["heldout"]["seeds"]
        edge_want = old["grid"][W.name("A", ch["s"], ch["move"], ch["j"])]["edge"] if L == "A" else old["heldout"]["edge"]
        edge_same = all(abs(x["edge"] - e) < 1e-9 for x, e in zip(runs, edge_want))
        files = [(x, old_dir / f"{W.name(L, ch['s'], ch['move'], ch['j'], seed=seed)}.lines.jsonl") for seed, x in zip(SEEDS, runs)]
        files = [(x, p) for x, p in files if p.exists()]
        same = sum(dumps(x["T"]).encode() == p.read_bytes() for x, p in files)
        passed = got == want and edge_same and same == len(files) > 0
        ok &= passed; ctrl_legal &= all(x["legal"] for x in runs)
        emit(f"1{L}. T467's fitted chart, layout {L}: misses {got} (T467 {want}), edge excess equal {edge_same}, "
             f"texts byte-identical {same} of {len(files)}: {'pass' if passed else 'FAIL'}")
    emit(f"2. Legality, control runs: {'pass' if ctrl_legal else 'FAIL'}")
    if not (ok and ctrl_legal):
        emit("", "Verdict: control-failed"); write(); sys.exit()

    keys = [(n, j, s, m) for n in NAMES for j in J_VALUES for s in S_VALUES for m in MOVES]
    grid = {}
    for key, x in zip(keys, pool.imap(run, [(n, "A", j, s, m, SEEDS[0]) for n, j, s, m in keys], chunksize=1)):
        grid[key] = dict(miss=len(x["miss"]), missed=x["miss"], edge=x["edge"], near=x["r"]["near"], dist=x["dist"], legal=x["legal"])
        print(stem(*key), grid[key]["miss"], f"{x['edge']:+.3f}", file=sys.stderr, flush=True)
    best = min(grid, key=lambda k: (grid[k]["miss"], close(grid[k]["edge"], "A")))
    chart, j, s, move = best
    res, gates = {}, {}
    for L in "AB":
        runs = five(chart, L, j, s, move)
        for seed, x in zip(SEEDS, runs):
            (out / filename(chart, j, s, move, L, seed)).write_text(dumps(x["T"]))
        res[L] = dict(seeds=[len(x["miss"]) for x in runs], edge=[x["edge"] for x in runs], near=[x["r"]["near"] for x in runs],
                      missed=[x["miss"] for x in runs], legal=all(x["legal"] for x in runs), traits=[x["r"] for x in runs])
        res[L]["median"] = statistics.median(res[L]["seeds"]); res[L]["edge_median"] = statistics.median(res[L]["edge"])
        vl, gl = TW.flat(W.V[L]), TW.flat(runs[0]["T"]); n = min(sum(map(len, vl)), sum(map(len, gl)))
        for label, lines in ((f"Voynich {L}", vl), (f"Walk {L}", gl)):
            c = G.first(lines, n)
            gates[label] = dict(tokens=n, excess=G.edge_excess(c), singles=G.singleton_share(c), h2=G.h2(c))

    legal = all(g["legal"] for g in grid.values()) and res["A"]["legal"] and res["B"]["legal"]
    within = [k for k in grid if close(grid[k]["edge"], "A") <= .25]
    favored = res["B"]["median"] <= 4 and all(close(res[L]["edge_median"], L) <= .25 for L in "AB")
    verdict = "control-failed" if not legal else "favored" if favored else "refuted" if not within else "undecided"

    emit("", f"Legality, all grid and chosen runs: {legal}", "", "### Scan on A, by chart (18 settings each, seed 455)", "",
         "| Chart | Fewest misses | Median misses | Settings with edge excess within 25% | Fewest misses among those |",
         "|---|---:|---:|---:|---:|")
    for n in NAMES:
        g = [v for k, v in grid.items() if k[0] == n]; w = [grid[k]["miss"] for k in within if k[0] == n]
        emit(f"| {n} | {min(v['miss'] for v in g)} | {statistics.median(v['miss'] for v in g)} | {len(w)} | {min(w) if w else '-'} |")
    emit("", f"Voynich edge excess: A {E['A']:+.3f}, B {E['B']:+.3f}.", "",
         f"Chosen on A: chart {chart}, j = {j}, s = {s}, {move} (seed 455: {grid[best]['miss']} misses, "
         f"edge excess {grid[best]['edge']:+.3f}).", "", "### Chosen setting, seeds 455-459", "",
         "| Layout | Misses per seed | Median | Edge excess, median | Off Voynich | Near-repeat excess, mean (Voynich) |",
         "|---|---|---:|---:|---:|---:|")
    for L in "AB":
        r = res[L]
        emit(f"| {L}{' (held out)' if L == 'B' else ''} | {' '.join(map(str, r['seeds']))} | {r['median']} | {r['edge_median']:+.3f} | "
             f"{(r['edge_median'] - E[L]) / E[L]:+.1%} | {statistics.mean(r['near']):+.1%} ({W.TV[L]['near']:+.1%}) |")
    for L in "AB":
        emit("", f"Layout {L}, seed 455:", "")
        emit(*TW.trait_table([(f"Voynich {L}", W.TV[L]), ("Walk, unfitted chart", res[L]["traits"][0])], W.TV[L]))
    emit("", "Times each trait is missed in B (of 5): " + ", ".join(
        f"{SC.LABEL[k]} {sum(k in m for m in res['B']['missed'])}" for k in T4.KEYS if any(k in m for m in res["B"]["missed"])) + ".")
    emit("", "### Gates (descriptive, equal token counts, seed 455)", "",
         "| Text | Tokens | Edge excess (bits) | Singleton share | h2 (bits) |", "|---|---:|---:|---:|---:|")
    for label, g in gates.items():
        emit(f"| {label} | {g['tokens']:,} | {g['excess']:.3f} | {g['singles']:.3f} | {g['h2']:.3f} |")
    emit("", f"Verdict: {verdict}")
    write()
    json.dump(dict(voynich_edge=E, charts={L: {n: CHARTS[L][n][1] for n in NAMES} for L in "AB"},
                   grid={stem(*k): v for k, v in grid.items()}, chosen=dict(chart=chart, j=j, s=s, move=move),
                   results=res, gates=gates, verdict=verdict), open(out / "t486.json", "w"), indent=1)
