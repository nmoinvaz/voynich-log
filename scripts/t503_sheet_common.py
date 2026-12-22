"""T503: T498's sheet revisions, each edit drawn by how many rows already hold the result. Plan: results/t503/plan.md.
Usage: PYTHONHASHSEED=0 t503_sheet_common.py REPO BIBLES WORK DL OUTDIR"""
import collections, json, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import gates as G  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402
import t455_table_walk as TW  # noqa: E402
import t467_walk_junction as T7  # noqa: E402
import t487_sheet_revision as T9  # noqa: E402
import t498_sheet_mutate as T8  # noqa: E402

SEEDS, R_VALUES = T8.SEEDS, T8.R_VALUES
V, TV, TAB, SUITS, BOUNDS, GRAMMAR = T8.V, T8.TV, T8.TAB, T8.SUITS, T8.BOUNDS, T8.GRAMMAR


def mutated(L, r, seed, weighted):
    """T498's sheets; weighted draws each edit by its row count on the previous sheet."""
    rnd = random.Random(f"t498-{seed}"); tab = TAB[L]; out = [tab]; fallback = 0
    for _ in BOUNDS[L]:
        old, tab = tab, [list(c) for c in tab]
        for k, col in enumerate(tab):
            held = collections.Counter(old[k])
            for i in rnd.sample(range(TW.ROWS), round(r * TW.ROWS)):
                new = T8.edits(old[k][(i + rnd.choice((-1, 0, 1))) % TW.ROWS], GRAMMAR[L][k])
                if not new: continue
                w = [held[p] for p in new]
                if weighted and any(w): col[i] = rnd.choices(new, w)[0]
                else: col[i] = rnd.choice(new); fallback += weighted
        out.append(tab)
    return out, fallback


def run(job):
    kind, L, r, seed = job
    if kind == "control": return T8.run(("control", L, r, seed))
    sk = SC.skeleton(V[L]); n = sum(c for pg in sk for c, _ in pg); at = BOUNDS[L]
    tabs, fallback = mutated(L, r, seed, kind == "common")
    sh = [(t, T9.rows_for(t, SUITS[L])) for t in tabs]
    pilot = T9.compose(sh, at, n, seed)[0]
    scale = SC.mean_len(pilot[:20000]) / SC.mean_len(SC.words(V[L]))
    ws, starts = T9.compose(sh, at, n, seed, sk, scale)
    cuts = [0, *at, n]
    legal = all(TW.legal(t, ws[a:b]) for (t, _), a, b in zip(sh, cuts, cuts[1:]))
    T = T7.lay(ws, sk, starts)
    m = T4.measures(T, T4.SEED)
    return dict(T=T, r=m, drift=m["drift"], miss=T4.misses(m, TV[L]), dist=TW.distance(m, TV[L]), legal=legal,
                types=m["types"], parts=[len(set(c)) for c in tabs[-1]], fallback=fallback)


def summary(runs):
    return dict(T9.summary(runs), types=[x["types"] for x in runs], parts=[x["parts"] for x in runs],
                fallback=[x["fallback"] for x in runs])


def name(L, r, seed):
    return f"common_r{round(r * 100):03d}_{L}" + ("" if seed == SEEDS[0] else f"_seed{seed}")


def med(x):
    return statistics.median(x)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    for L in "AB":
        V[L] = SC.structure(L); TV[L] = T4.measures(V[L], T4.SEED); TAB[L] = TW.table(SC.words(V[L]))
        SUITS[L] = T9.suits(L); BOUNDS[L] = T9.bounds(L)
        GRAMMAR[L] = [set().union(*map(T8.pairs, col)) for col in TAB[L]]
    old = json.load(open(out.parent / "t467" / "t467.json"))
    prev = json.load(open(out.parent / "t498" / "t498.json"))
    pool = multiprocessing.get_context("fork").Pool(2)
    md = ["## T503: sheet revisions that favor parts already common", "",
          "Voynich drift: " + "; ".join(f"{L}: rho {TV[L]['drift'][0]:+.3f}, p {TV[L]['drift'][1]:.3f}" for L in "AB") +
          ". All runs with PYTHONHASHSEED=0."]
    res = dict(voynich=TV)

    def emit(*lines):
        md.extend(lines); print("\n".join(lines), flush=True)

    def setting(kind, L, r):
        runs = pool.map(run, [(kind, L, r, seed) for seed in SEEDS], chunksize=1)
        print(kind, L, r, [round(x["drift"][0], 3) for x in runs], [len(x.get("miss", ())) for x in runs],
              file=sys.stderr, flush=True)
        return runs

    def finish(verdict):
        emit("", f"Verdict: {verdict}"); res["verdict"] = verdict
        (out / "t503.md").write_text("\n".join(md) + "\n"); json.dump(res, open(out / "t503.json", "w"), indent=1)
        sys.exit()

    print("\n".join(md))
    emit("", "### Controls", "")
    timm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    TM = {L: T4.measures(TW.pour(timm, V[L]), T4.SEED) for L in "AB"}
    tm = {L: len(T4.misses(TM[L], TV[L])) for L in "AB"}; c1 = tm == {"A": 7, "B": 4}
    emit(f"1. Harness: Timm misses {tm['A']} in A and {tm['B']} in B: {'pass' if c1 else 'FAIL'}")

    off = {L: setting("common", L, 0) for L in "AB"}
    want = {"A": old["grid"]["A_s04_jump_j050"]["seeds"], "B": old["heldout"]["seeds"]}
    got = {L: [len(x["miss"]) for x in off[L]] for L in "AB"}
    files = [(out.parent / "t467" / f"{T7.name(L, T9.S, T9.MOVE, T9.J, False, seed)}.lines.jsonl", x)
             for L in "AB" for seed, x in zip(SEEDS, off[L])]
    files = [(f, x) for f, x in files if f.exists()]
    same = sum(f.read_bytes() == T9.text(x["T"]).encode() for f, x in files); c2 = got == want and same == len(files) == 6
    emit(f"2. r = 0 against T467: misses A {got['A']} (T467 {want['A']}), B {got['B']} (T467 {want['B']}); "
         f"{same} of {len(files)} saved texts byte-identical: {'pass' if c2 else 'FAIL'}")

    uni = {L: setting("uniform", L, .1) for L in "AB"}
    same = sum((out.parent / "t498" / f"{T9.name(L, .1, seed).replace('q_', 'mut_')}.lines.jsonl").read_bytes() ==
               T9.text(x["T"]).encode() for L in "AB" for seed, x in zip(SEEDS, uni[L])); c3 = same == 10
    emit(f"3. Weighting off at r = 0.1 against T498: {same} of 10 saved texts byte-identical: {'pass' if c3 else 'FAIL'}")

    ctl = {r: T8.rhos(setting("control", "A", r)) for r in R_VALUES}
    passed = [r for r in R_VALUES if sum(v > .15 for v in ctl[r]["rho"]) >= 4]
    c4 = all(g["legal"] for g in ctl.values()) and all(x["legal"] for d in (off, uni) for L in "AB" for x in d[L])
    emit(f"4. Legality, each word on the sheet in use (control runs): {'pass' if c4 else 'FAIL'}")
    emit(f"5. Progressive sheets make drift, A (rho > .15 in at least 4 of 5 seeds): at r = "
         f"{', '.join(map(str, passed)) or 'no grid value'}; rho equal to T498's: "
         f"{all(ctl[r]['rho'] == prev['control'][str(r)]['rho'] for r in R_VALUES)}: {'pass' if passed else 'FAIL'}")
    emit("", "### Positive control: progressive sheets, A layout", "", *T8.HEAD, *(T8.rho_row(r, g) for r, g in ctl.items()))
    res.update(control={str(r): g for r, g in ctl.items()}, off={L: summary(off[L]) for L in "AB"},
               uniform_r010={L: summary(uni[L]) for L in "AB"})
    if not (c1 and c2 and c3 and c4 and passed): finish("control-failed")

    runsA = {r: setting("common", "A", r) for r in R_VALUES}
    grid = {r: summary(x) for r, x in runsA.items()}
    ok = [r for r in R_VALUES if grid[r]["matched"] >= 3]
    best = (min(ok, key=lambda r: (grid[r]["median"], grid[r]["mean"], grid[r]["dist"])) if ok else
            max(R_VALUES, key=lambda r: med(grid[r]["rho"])))
    res.update(grid={str(r): g for r, g in grid.items()}, matching=ok, chosen=best)
    emit("", "### Weighted revisions, grid on A (r = 0 is T467)", "", *T9.HEAD,
         T9.grow(0, res["off"]["A"]), *(T9.grow(r, g) for r, g in grid.items()))
    emit("", f"r values whose drift matches in A: {', '.join(map(str, ok)) or 'none'}. " +
         (f"Chosen: r = {best}." if ok else f"Shown for description only: r = {best}; B is not scored."))
    shown = {"A": runsA[best]}
    held = None
    if ok:
        shown["B"] = setting("common", "B", best); held = res["heldout"] = summary(shown["B"])
        res["heldout_traits"] = [x["r"] for x in shown["B"]]
        emit("", "### Held-out B", "", *T9.HEAD, T9.grow(0, res["off"]["B"]), T9.grow(best, held))
    res["traits_A"] = [x["r"] for x in shown["A"]]
    for L, runs in shown.items():
        for seed, x in zip(SEEDS, runs): (out / f"{name(L, best, seed)}.lines.jsonl").write_text(T9.text(x["T"]))
    for L, runs in shown.items():
        g = grid[best] if L == "A" else held
        emit("", f"### Layout {L}, seed 455" + (" (held out)" if L == "B" else ""), "")
        emit(*TW.trait_table([(f"Voynich {L}", TV[L]), (f"r = {best}", runs[0]["r"]), ("r = 0 (T467)", off[L][0]["r"]),
                              ("Timm", TM[L])], TV[L]))
        emit("", f"Times each trait is missed (of 5 seeds) at r = {best}: " +
             ", ".join(f"{SC.LABEL[k]} {v}" for k, v in g["missed"].items() if v) + ".")

    emit("", "### Word stock and last sheet (descriptive, medians of 5 seeds)", "",
         "Types per 10k tokens. T498 is its uniform draw at the same r. Parts are distinct prefix / core / suffix parts on the",
         "last sheet. Fallback is the share of revised rows drawn uniformly because every candidate was new.", "",
         f"| Layout A, r | Voynich | T498 types | T503 types | T503 parts | Fallback |", "|---:|---:|---:|---:|---|---:|")

    def parts_row(g):
        return " / ".join(str(med(c)) for c in zip(*g["parts"]))

    def fall(L, r, g):
        n = 3 * len(BOUNDS[L]) * round(r * TW.ROWS)
        return med(g["fallback"]) / n if n else 0

    types498 = res["types498"] = {}
    for r in R_VALUES:
        types498[str(r)] = [x["types"] for x in (uni["A"] if r == .1 else setting("uniform", "A", r))]
        emit(f"| {r} | {TV['A']['types']:,.0f} | {med(types498[str(r)]):,.0f} | {med(grid[r]['types']):,.0f} | "
             f"{parts_row(grid[r])} | {fall('A', r, grid[r]):.1%} |")
    emit("", "First sheet, distinct parts: " + "; ".join(
        f"{L}: {' / '.join(str(len(set(c))) for c in TAB[L])}" for L in "AB") + ".")
    if held:
        emit(f"B at r = {best}: {med(held['types']):,.0f} types (Voynich B {TV['B']['types']:,.0f}), parts "
             f"{parts_row(held)}, fallback {fall('B', best, held):.1%}.")

    emit("", "### Gates (descriptive, equal token counts, seed 455)", "",
         "| Text | Tokens | Edge excess (bits) | Singleton share | h2 (bits) |", "|---|---:|---:|---:|---:|")
    gates = res["gates"] = {}
    for L, runs in shown.items():
        texts = [(f"Voynich {L}", V[L]), (f"r = {best} {L}", runs[0]["T"]), (f"r = 0 {L}", off[L][0]["T"])]
        n = min(len(SC.words(T)) for _, T in texts)
        for label, T in texts:
            c = G.first(TW.flat(T), n)
            x = gates[label] = dict(tokens=n, excess=G.edge_excess(c), singles=G.singleton_share(c), h2=G.h2(c))
            emit(f"| {label} | {n:,} | {x['excess']:.3f} | {x['singles']:.3f} | {x['h2']:.3f} |")
    legal = all(g["legal"] for g in grid.values()) and (held is None or held["legal"])
    emit("", f"Legality, all weighted runs: {legal}")
    near = bool(ok) and abs(med(grid[best]["rho"]) - TV["A"]["drift"][0]) <= .25 * TV["A"]["drift"][0]
    finish("control-failed" if not legal else "refuted" if all(grid[r]["median"] >= 6 for r in ok) else
           "favored" if held["matched"] >= 3 and near and grid[best]["median"] <= 4 and held["median"] <= 4 else "undecided")
