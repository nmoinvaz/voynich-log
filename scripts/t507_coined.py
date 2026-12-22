"""T507: T503's revisions, a share u of them coining a form new to the column. Plan and rules: results/t507/plan.md.
Usage: PYTHONHASHSEED=0 t507_coined.py REPO BIBLES WORK DL OUTDIR"""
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
import t506_quire_stock as Q  # noqa: E402

R, U_VALUES, FRESH = .2, (.05, .1, .2, .4, .8), range(460, 465)
SEEDS = T8.SEEDS
V, TV, TAB, SUITS, BOUNDS, GRAMMAR = T8.V, T8.TV, T8.TAB, T8.SUITS, T8.BOUNDS, T8.GRAMMAR


def mutated(L, u, seed):
    """T503's sheets; with probability u an edit is drawn among the forms no row of the column holds."""
    rnd = random.Random(f"t498-{seed}"); tab = TAB[L]; out = [tab]
    for _ in BOUNDS[L]:
        old, tab = tab, [list(c) for c in tab]
        for k, col in enumerate(tab):
            held = collections.Counter(old[k])
            for i in rnd.sample(range(TW.ROWS), round(R * TW.ROWS)):
                new = T8.edits(old[k][(i + rnd.choice((-1, 0, 1))) % TW.ROWS], GRAMMAR[L][k])
                if not new: continue
                w = [held[p] for p in new]
                unheld = [p for p, n in zip(new, w) if not n] if u and rnd.random() < u else []
                if unheld: col[i] = rnd.choice(unheld)
                elif any(w): col[i] = rnd.choices(new, w)[0]
                else: col[i] = rnd.choice(new)
        out.append(tab)
    return out


def run(job):
    kind, L, u, seed = job
    if kind == "control": return T8.run(("control", L, u, seed))
    sk = SC.skeleton(V[L]); n = sum(c for pg in sk for c, _ in pg); at = BOUNDS[L]
    tabs = mutated(L, u, seed)
    sh = [(t, T9.rows_for(t, SUITS[L])) for t in tabs]
    pilot = T9.compose(sh, at, n, seed)[0]
    scale = SC.mean_len(pilot[:20000]) / SC.mean_len(SC.words(V[L]))
    ws, starts = T9.compose(sh, at, n, seed, sk, scale)
    cuts = [0, *at, n]
    legal = all(TW.legal(t, ws[a:b]) for (t, _), a, b in zip(sh, cuts, cuts[1:]))
    T = T7.lay(ws, sk, starts)
    m = T4.measures(T, T4.SEED)
    return dict(T=T, r=m, drift=m["drift"], miss=T4.misses(m, TV[L]), dist=TW.distance(m, TV[L]), legal=legal,
                types=m["types"], singles=G.singleton_share(TW.flat(T)), stock=Q.stock(ws, at))


def summary(runs):
    return dict(T9.summary(runs), types=[x["types"] for x in runs], singles=[x["singles"] for x in runs],
                stock=[x["stock"] for x in runs])


def name(L, u, seed):
    return f"common_r{round(R * 100):03d}_u{round(u * 100):03d}_{L}_seed{seed}"


def med(x):
    return statistics.median(x)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    for L in "AB":
        V[L] = SC.structure(L); TV[L] = T4.measures(V[L], T4.SEED); TAB[L] = TW.table(SC.words(V[L]))
        SUITS[L] = T9.suits(L); BOUNDS[L] = T9.bounds(L)
        GRAMMAR[L] = [set().union(*map(T8.pairs, col)) for col in TAB[L]]
    prev = json.load(open(out.parent / "t503" / "t503.json"))
    pool = multiprocessing.get_context("fork").Pool(2)
    md = ["## T507: common-part revisions that now and then coin a new form", "",
          "Voynich drift: " + "; ".join(f"{L}: rho {TV[L]['drift'][0]:+.3f}" for L in "AB") + ". r = 0.2."]
    res = dict(voynich=TV)

    def emit(*lines):
        md.extend(lines); print("\n".join(lines), flush=True)

    def setting(kind, L, u, seeds=SEEDS):
        runs = pool.map(run, [(kind, L, u, seed) for seed in seeds], chunksize=1)
        print(kind, L, u, [round(x["drift"][0], 3) for x in runs], [len(x.get("miss", ())) for x in runs],
              [round(x.get("singles", 0), 3) for x in runs], file=sys.stderr, flush=True)
        return runs

    def finish(verdict):
        emit("", f"Verdict: {verdict}"); res["verdict"] = verdict
        (out / "t507.md").write_text("\n".join(md) + "\n"); json.dump(res, open(out / "t507.json", "w"), indent=1)
        sys.exit()

    print("\n".join(md))
    emit("", "### Controls", "")
    timm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    TM = {L: T4.measures(TW.pour(timm, V[L]), T4.SEED) for L in "AB"}
    tm = {L: len(T4.misses(TM[L], TV[L])) for L in "AB"}; c1 = tm == {"A": 7, "B": 4}
    emit(f"1. Harness: Timm misses {tm['A']} in A and {tm['B']} in B: {'pass' if c1 else 'FAIL'}")
    off = {L: setting("common", L, 0) for L in "AB"}
    same = sum((out.parent / "t503" / f"common_r020_{L}{'' if s == SEEDS[0] else f'_seed{s}'}.lines.jsonl").read_bytes() ==
               T9.text(x["T"]).encode() for L in "AB" for s, x in zip(SEEDS, off[L])); c2 = same == 10
    emit(f"2. u = 0 against T503: {same} of 10 saved texts byte-identical: {'pass' if c2 else 'FAIL'}")
    ctl = {r: T8.rhos(setting("control", "A", r)) for r in T8.R_VALUES}
    passed = [r for r in ctl if sum(v > .15 for v in ctl[r]["rho"]) >= 4]
    c3 = all(g["legal"] for g in ctl.values()) and all(x["legal"] for L in "AB" for x in off[L])
    emit(f"3. Legality, each word on the sheet in use (control runs): {'pass' if c3 else 'FAIL'}")
    emit(f"4. Progressive sheets make drift, A: at r = {', '.join(map(str, passed)) or 'no grid value'}; rho equal to "
         f"T503's: {all(ctl[r]['rho'] == prev['control'][str(r)]['rho'] for r in ctl)}: {'pass' if passed else 'FAIL'}")
    res.update(off={L: summary(off[L]) for L in "AB"})
    if not (c1 and c2 and c3 and passed): finish("control-failed")

    real = {L: G.singleton_share(TW.flat(V[L])) for L in "AB"}; res["singles"] = real

    def gap(g, L):
        return abs(med(g["singles"]) - real[L]) / real[L]

    runsA = {u: setting("common", "A", u) for u in U_VALUES}
    grid = {u: summary(x) for u, x in runsA.items()}
    near = [u for u in U_VALUES if gap(grid[u], "A") <= .1]
    best = (min(near, key=lambda u: (grid[u]["median"], grid[u]["mean"], gap(grid[u], "A"))) if near else
            min(U_VALUES, key=lambda u: (gap(grid[u], "A"), grid[u]["median"])))
    runsB = setting("common", "B", best, FRESH); held = summary(runsB)
    res.update(grid={str(u): g for u, g in grid.items()}, near=near, chosen=best, heldout=held,
               traits_A=[x["r"] for x in runsA[best]], heldout_traits=[x["r"] for x in runsB])

    head = ["| u | Singletons | Gap | Types per 10k | Drift rho, median | Drift matched | Traits missed | Median | Mean |",
            "|---:|---:|---:|---:|---:|---:|---|---:|---:|"]

    def row(u, g, L):
        return (f"| {u} | {med(g['singles']):.3f} | {(med(g['singles']) - real[L]) / real[L]:+.1%} | {med(g['types']):,.0f} | "
                f"{med(g['rho']):+.3f} | {g['matched']} of 5 | {' '.join(map(str, g['seeds']))} | {g['median']} | {g['mean']:.1f} |")

    emit("", f"### Grid on A (Voynich singletons {real['A']:.3f}, types {TV['A']['types']:,.0f}; u = 0 is T503)", "", *head,
         row(0, res["off"]["A"], "A"), *(row(u, g, "A") for u, g in grid.items()))
    emit("", f"u within 10% on singletons: {', '.join(map(str, near)) or 'none'}. Chosen: u = {best}.")
    emit("", f"### Held-out B, seeds 460-464 (Voynich singletons {real['B']:.3f}, types {TV['B']['types']:,.0f})", "", *head,
         row(best, held, "B"), "", f"u = 0 on seeds 455-459, for comparison: {row(0, res['off']['B'], 'B')}")

    shown = {"A": (runsA[best], SEEDS, grid[best]), "B": (runsB, FRESH, held)}
    for L, (runs, seeds, g) in shown.items():
        for seed, x in zip(seeds, runs):
            stem = out / name(L, best, seed)
            Path(f"{stem}.lines.jsonl").write_text(T9.text(x["T"]))
            Path(f"{stem}.layout.json").write_text(json.dumps([[len(p) for p in pg] for pg in x["T"]]) + "\n")
        emit("", f"### Layout {L}, seed {seeds[0]}" + (" (held out)" if L == "B" else ""), "")
        emit(*TW.trait_table([(f"Voynich {L}", TV[L]), (f"u = {best}", runs[0]["r"]), ("u = 0 (T503)", off[L][0]["r"]),
                              ("Timm", TM[L])], TV[L]))
        emit("", f"Times each trait is missed (of 5 seeds) at u = {best}: " +
             ", ".join(f"{SC.LABEL[k]} {v}" for k, v in g["missed"].items() if v) + ".")

    emit("", f"### Quire word stock at u = {best} (T506 traits, medians of 5 seeds)", "",
         "| Text | Types per quire, first 1,000 tokens | Rho | Seeds that fall | New share |", "|---|---|---:|---:|---:|")
    for L, (runs, _, g) in shown.items():
        for label, x in ((f"Voynich {L}", [Q.stock(SC.words(V[L]), BOUNDS[L])]), (f"u = {best} {L}", g["stock"]),
                         (f"u = 0 {L}", res["off"][L]["stock"])):
            falls = f"{sum(s['falls'] for s in x)} of {len(x)}" if L == "A" else "abstain"
            emit(f"| {label} | {' '.join(f'{med(c):g}' for c in zip(*(s['types'] for s in x)))} | "
                 f"{med([s['rho'] for s in x]):+.2f} | {falls} | {med([s['new'] for s in x]):.3f} |")

    legal = held["legal"] and all(g["legal"] for g in grid.values())
    emit("", f"Legality, all runs: {legal}")
    a = grid[best]
    finish("control-failed" if not legal else
           "refuted" if not any(grid[u]["median"] <= 4 for u in near) else
           "favored" if a["matched"] >= 3 and held["matched"] >= 3 and a["median"] <= 3 and held["median"] <= 2
           and gap(a, "A") <= .1 else "undecided")
