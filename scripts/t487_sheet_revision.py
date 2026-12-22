"""T487: T467's table walk with the sheet of word parts revised at each new quire. Plan and rules: results/t487/plan.md.
Usage: t487_sheet_revision.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import gates as G  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402
import t455_table_walk as TW  # noqa: E402
import t467_walk_junction as T7  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t459_hands import page_info  # noqa: E402

SEEDS = TW.SEEDS
S, MOVE, J = .4, "jump", .5
R_VALUES = (.05, .1, .2, .4, .7, 1.0)
V, TV, TAB, SUITS, BOUNDS = {}, {}, {}, {}, {}


def bounds(L):
    """Token index in the layout pour at which each new quire starts."""
    info, pages, last = page_info(), [], None
    for lang, pg, *_ in zl_lines(vx.REPO):
        if lang == L and pg != last: pages.append(pg); last = pg
    assert len(pages) == len(V[L])
    out, k = [], 0
    for i, (pg, sk) in enumerate(zip(pages, SC.skeleton(V[L]))):
        if i and info[pg]["quire"] != info[pages[i - 1]]["quire"]: out.append(k)
        k += sum(n for n, _ in sk)
    return out


def suits(L):
    """The chart itself: suiting prefix heads after each glyph, whatever sheet is in use."""
    every = sorted({TW.parts(w)[0] for w in SC.words(V[L])})
    return {g: {"" if h == "empty" else h for h in heads} for g, (heads, _) in T7.chart(V[L], every)[1].items()}


def rows_for(tab, chart):
    out = {g: [i for i, p in enumerate(tab[0]) if (p[0] if p else "") in heads] for g, heads in chart.items()}
    return {g: rows for g, rows in out.items() if rows}


def sheets(L, r, seed):
    """One (sheet, suiting rows) per quire, each revised from the one before."""
    rnd = random.Random(f"t487-{seed}"); words = SC.words(V[L]); tab = TAB[L]; out = [tab]
    for _ in BOUNDS[L]:
        tab = [list(c) for c in tab]
        for k, col in enumerate(tab):
            for i in rnd.sample(range(TW.ROWS), round(r * TW.ROWS)): col[i] = TW.parts(rnd.choice(words))[k]
        out.append(tab)
    return [(t, rows_for(t, SUITS[L])) for t in out]


def compose(sh, at, n, seed, skel=None, scale=None):
    """T467's compose, taking the next sheet when the word count reaches the next entry of `at`."""
    rnd = random.Random(seed); side = random.Random(f"t467-{seed}")
    tab, link = sh[0]; q = 0
    row = [rnd.randrange(TW.ROWS) for _ in tab]; out, starts = [], []
    widths = iter([(cnt, w * scale) for sk in skel for cnt, w in sk]) if skel else None
    left, width, cl = 0, 0, 0

    def word():
        return sum((c[r] for c, r in zip(tab, row)), ())

    def fresh():
        while True:
            row[0] = side.randrange(TW.ROWS)
            if word(): return word()

    while len(out) < n:
        if q < len(at) and len(out) == at[q]: q += 1; tab, link = sh[q]
        for i in range(len(tab)):
            if rnd.random() < S: continue
            row[i] = rnd.randrange(TW.ROWS)
        new_para = skel is not None and left == 0
        if out and not new_para and side.random() < J and out[-1][-1] in link:
            row[0] = side.choice(link[out[-1][-1]])
        w = word()
        if new_para: w = fresh()
        if not w: continue
        if skel is not None:
            if new_para: (left, width), cl = next(widths), 0
            over = not new_para and cl + len(w) > width
            if over: w = fresh()
            if new_para or over: starts.append(len(out)); cl = 0
            cl += len(w); left -= 1
        out.append(w)
    return out, starts


def run(job):
    L, r, seed = job
    sk = SC.skeleton(V[L]); n = sum(c for pg in sk for c, _ in pg); sh = sheets(L, r, seed); at = BOUNDS[L]
    pilot = compose(sh, at, n, seed)[0]
    scale = SC.mean_len(pilot[:20000]) / SC.mean_len(SC.words(V[L]))
    ws, starts = compose(sh, at, n, seed, sk, scale)
    T = T7.lay(ws, sk, starts); m = T4.measures(T, T4.SEED)
    cuts = [0, *at, n]
    legal = all(TW.legal(t, ws[a:b]) for (t, _), a, b in zip(sh, cuts, cuts[1:]))
    return dict(T=T, r=m, miss=T4.misses(m, TV[L]), dist=TW.distance(m, TV[L]), legal=legal)


def text(T):
    return "".join(json.dumps([list(w) for w in ln]) + "\n" for ln in TW.flat(T))


def name(L, r, seed):
    return f"q_r{round(r * 100):03d}_{L}" + ("" if seed == SEEDS[0] else f"_seed{seed}")


def summary(runs):
    n = [len(x["miss"]) for x in runs]; d = [x["r"]["drift"] for x in runs]
    return dict(seeds=n, median=statistics.median(n), mean=statistics.mean(n), dist=statistics.mean(x["dist"] for x in runs),
                rho=[a for a, _ in d], p=[b for _, b in d], matched=sum("drift" not in x["miss"] for x in runs),
                legal=all(x["legal"] for x in runs), missed={k: sum(k in x["miss"] for x in runs) for k in T4.KEYS})


HEAD = ["| r | Drift rho, seeds 455-459 | Median rho | Highest p | Drift matched | Traits missed | Median | Mean | Distance (bands) |",
        "|---:|---|---:|---:|---:|---|---:|---:|---:|"]


def grow(r, g):
    return (f"| {r} | {' '.join(f'{v:+.3f}' for v in g['rho'])} | {statistics.median(g['rho']):+.3f} | {max(g['p']):.3f} | "
            f"{g['matched']} of 5 | {' '.join(map(str, g['seeds']))} | {g['median']} | {g['mean']:.1f} | {g['dist']:.2f} |")


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    for L in "AB":
        V[L] = SC.structure(L); TV[L] = T4.measures(V[L], T4.SEED); TAB[L] = TW.table(SC.words(V[L]))
        SUITS[L] = suits(L); BOUNDS[L] = bounds(L)
        assert rows_for(TAB[L], SUITS[L]) == T7.chart(V[L], TAB[L][0])[0]
    old = json.load(open(out.parent / "t467" / "t467.json"))
    pool = multiprocessing.get_context("fork").Pool(2)
    md = ["## T487: the sheet of word parts revised at each new quire", "",
          "Sheets: " + "; ".join(f"{L}: {len(BOUNDS[L]) + 1}" for L in "AB") + ". Voynich drift: " +
          "; ".join(f"{L}: rho {TV[L]['drift'][0]:+.3f}, p {TV[L]['drift'][1]:.3f}" for L in "AB") + "."]

    def emit(*lines):
        md.extend(lines); print("\n".join(lines), flush=True)

    def setting(L, r):
        runs = pool.map(run, [(L, r, seed) for seed in SEEDS], chunksize=1)
        print(L, r, [len(x["miss"]) for x in runs], [round(x["r"]["drift"][0], 3) for x in runs], file=sys.stderr, flush=True)
        return runs

    def stop():
        emit("", "Verdict: control-failed"); (out / "t487.md").write_text("\n".join(md) + "\n"); sys.exit()

    print("\n".join(md))
    emit("", "### Controls", "")
    timm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    TM = {L: T4.measures(TW.pour(timm, V[L]), T4.SEED) for L in "AB"}
    tm = {L: len(T4.misses(TM[L], TV[L])) for L in "AB"}; c1 = tm == {"A": 7, "B": 4}
    emit(f"1. Harness: Timm misses {tm['A']} in A and {tm['B']} in B: {'pass' if c1 else 'FAIL'}")
    off = {L: setting(L, 0) for L in "AB"}
    want = {"A": old["grid"]["A_s04_jump_j050"]["seeds"], "B": old["heldout"]["seeds"]}
    got = {L: [len(x["miss"]) for x in off[L]] for L in "AB"}
    files = [(L, seed, x) for L in "AB" for seed, x in zip(SEEDS, off[L])]
    files = [(out.parent / "t467" / f"{T7.name(L, S, MOVE, J, False, seed)}.lines.jsonl", x) for L, seed, x in files]
    files = [(f, x) for f, x in files if f.exists()]
    same = sum(f.read_text() == text(x["T"]) for f, x in files); c2 = got == want and same == len(files) == 6
    emit(f"2. r = 0 against T467: misses A {got['A']} (T467 {want['A']}), B {got['B']} (T467 {want['B']}); "
         f"{same} of {len(files)} saved texts byte-identical: {'pass' if c2 else 'FAIL'}")
    full = setting("A", 1.0)
    c3 = all(x["legal"] for x in off["A"] + off["B"] + full)
    emit(f"3. Legality, each word on the sheet in use (control runs): {'pass' if c3 else 'FAIL'}")
    s0, s1 = summary(off["A"]), summary(full)
    c4 = min(s1["rho"]) > max(s0["rho"]) and max(s1["p"]) < .01
    emit(f"4. The mechanism can make drift, A: rho at r = 1 {' '.join(f'{v:+.3f}' for v in s1['rho'])} (highest p "
         f"{max(s1['p']):.3f}); at r = 0 {' '.join(f'{v:+.3f}' for v in s0['rho'])}: {'pass' if c4 else 'FAIL'}")
    if not (c1 and c2 and c3 and c4): stop()

    runsA = {r: full if r == 1.0 else setting("A", r) for r in R_VALUES}
    grid = {r: summary(x) for r, x in runsA.items()}
    ok = [r for r in R_VALUES if grid[r]["matched"] >= 3]
    best = (min(ok, key=lambda r: (grid[r]["median"], grid[r]["mean"], grid[r]["dist"])) if ok else
            max(R_VALUES, key=lambda r: statistics.median(grid[r]["rho"])))
    runsB = setting("B", best); held = summary(runsB)
    for L, runs in (("A", runsA[best]), ("B", runsB)):
        for seed, x in zip(SEEDS, runs): (out / f"{name(L, best, seed)}.lines.jsonl").write_text(text(x["T"]))
    legal = held["legal"] and all(g["legal"] for g in grid.values())
    verdict = ("control-failed" if not legal else "refuted" if not ok else
               "favored" if held["matched"] >= 3 and grid[best]["median"] <= 3 and held["median"] <= 4 else "undecided")

    emit("", f"Legality, all runs: {legal}", "", "### Grid on A (r = 0 is the T467 control)", "", *HEAD,
         grow(0, s0), *(grow(r, g) for r, g in grid.items()))
    emit("", f"r values whose drift matches in A: {', '.join(map(str, ok)) or 'none'}. Chosen: r = {best}" +
         ("." if ok else " (highest median rho, description only)."))
    emit("", "### Held-out B", "", *HEAD, grow(0, summary(off["B"])), grow(best, held))
    for L, g, runs in (("A", grid[best], runsA[best]), ("B", held, runsB)):
        emit("", f"### Layout {L}, seed 455" + (" (held out)" if L == "B" else ""), "")
        emit(*TW.trait_table([(f"Voynich {L}", TV[L]), (f"r = {best}", runs[0]["r"]), ("r = 0 (T467)", off[L][0]["r"]),
                              ("Timm", TM[L])], TV[L]))
        emit("", f"Times each trait is missed (of 5 seeds) at r = {best}: " +
             ", ".join(f"{SC.LABEL[k]} {v}" for k, v in g["missed"].items() if v) + ".")

    emit("", "### Gates (descriptive, equal token counts, seed 455)", "",
         "| Text | Tokens | Edge excess (bits) | Singleton share | h2 (bits) |", "|---|---:|---:|---:|---:|")
    gates = {}
    for L, runs in (("A", runsA[best]), ("B", runsB)):
        texts = [(f"Voynich {L}", V[L]), (f"r = {best} {L}", runs[0]["T"]), (f"r = 0 {L}", off[L][0]["T"])]
        n = min(len(SC.words(T)) for _, T in texts)
        for label, T in texts:
            c = G.first(TW.flat(T), n)
            g = gates[label] = dict(tokens=n, excess=G.edge_excess(c), singles=G.singleton_share(c), h2=G.h2(c))
            emit(f"| {label} | {n:,} | {g['excess']:.3f} | {g['singles']:.3f} | {g['h2']:.3f} |")
    emit("", f"Verdict: {verdict}")
    (out / "t487.md").write_text("\n".join(md) + "\n")
    json.dump(dict(voynich=TV, off={L: summary(off[L]) for L in "AB"}, grid={str(r): g for r, g in grid.items()},
                   matching=ok, chosen=best, heldout=held, heldout_traits=[x["r"] for x in runsB], gates=gates,
                   verdict=verdict), open(out / "t487.json", "w"), indent=1)
