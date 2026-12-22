"""T498: T467's table walk with each quire's sheet mutated from the one before. Plan and rules: results/t498/plan.md.
Usage: PYTHONHASHSEED=0 t498_sheet_mutate.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, os, random, statistics, sys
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

SEEDS = TW.SEEDS
S, MOVE, J = T9.S, T9.MOVE, T9.J
R_VALUES = (.05, .1, .2, .4, .7, 1.0)
V, TAB, SUITS, BOUNDS, TV, GRAMMAR = T9.V, T9.TAB, T9.SUITS, T9.BOUNDS, T9.TV, {}


def pairs(part):
    s = ("^", *part, "$"); return set(zip(s, s[1:]))


def edits(part, ok):
    """The legal one-glyph edits of a part."""
    glyphs = sorted({a for a, _ in ok} - {"^"}); out = set()
    for i in range(len(part) + 1):
        for g in glyphs:
            out.add(part[:i] + (g,) + part[i:])
            if i < len(part): out.add(part[:i] + (g,) + part[i + 1:])
        if i < len(part): out.add(part[:i] + part[i + 1:])
    out.discard(part)
    return sorted(p for p in out if pairs(p) <= ok)


def mutated(L, r, seed):
    """One sheet per quire, rows of each mutated from rows of the sheet before."""
    rnd = random.Random(f"t498-{seed}"); tab = TAB[L]; out = [tab]
    for _ in BOUNDS[L]:
        old, tab = tab, [list(c) for c in tab]
        for k, col in enumerate(tab):
            for i in rnd.sample(range(TW.ROWS), round(r * TW.ROWS)):
                new = edits(old[k][(i + rnd.choice((-1, 0, 1))) % TW.ROWS], GRAMMAR[L][k])
                if new: col[i] = rnd.choice(new)
        out.append(tab)
    return out


def progressive(L, r, seed):
    """Control sheets: round(200 (1-r)^k) rows of the first sheet left at quire k, every new part unique."""
    rnd = random.Random(f"t498-{seed}"); tab = TAB[L]; out = [tab]; mark = 0
    first = [set(range(TW.ROWS)) for _ in tab]
    for q in range(1, len(BOUNDS[L]) + 1):
        tab = [list(c) for c in tab]
        for k, col in enumerate(tab):
            later = sorted(set(range(TW.ROWS)) - first[k])
            gone = rnd.sample(sorted(first[k]), len(first[k]) - round(TW.ROWS * (1 - r) ** q))
            for i in gone + rnd.sample(later, round(r * len(later))):
                mark += 1; col[i] = col[i] + (f"~{mark}",)
            first[k] -= set(gone)
            assert len(first[k]) == round(TW.ROWS * (1 - r) ** q) == sum(a == b for a, b in zip(col, TAB[L][k]))
        out.append(tab)
    return out


def walk(job):
    kind, L, r, seed = job
    sk = SC.skeleton(V[L]); n = sum(c for pg in sk for c, _ in pg); at = BOUNDS[L]
    sh = [(t, T9.rows_for(t, SUITS[L])) for t in {"control": progressive, "mutation": mutated}[kind](L, r, seed)]
    pilot = T9.compose(sh, at, n, seed)[0]
    scale = SC.mean_len(pilot[:20000]) / SC.mean_len(SC.words(V[L]))
    ws, starts = T9.compose(sh, at, n, seed, sk, scale)
    cuts = [0, *at, n]
    legal = all(TW.legal(t, ws[a:b]) for (t, _), a, b in zip(sh, cuts, cuts[1:]))
    return T7.lay(ws, sk, starts), legal


def run(job):
    T, legal = walk(job); L = job[1]
    if job[0] == "control": return dict(drift=SC.drift(SC.equal_pages(T)), legal=legal)
    m = T4.measures(T, T4.SEED)
    return dict(T=T, r=m, drift=m["drift"], miss=T4.misses(m, TV[L]), dist=TW.distance(m, TV[L]), legal=legal)


HEAD = ["| r | Drift rho, seeds 455-459 | Median rho | Highest p |", "|---:|---|---:|---:|"]


def rhos(runs):
    d = [x["drift"] for x in runs]
    return dict(rho=[a for a, _ in d], p=[b for _, b in d], legal=all(x["legal"] for x in runs))


def rho_row(r, g):
    return f"| {r} | {' '.join(f'{v:+.3f}' for v in g['rho'])} | {statistics.median(g['rho']):+.3f} | {max(g['p']):.3f} |"


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    for L in "AB":
        V[L] = SC.structure(L); TV[L] = T4.measures(V[L], T4.SEED); TAB[L] = TW.table(SC.words(V[L]))
        SUITS[L] = T9.suits(L); BOUNDS[L] = T9.bounds(L)
        GRAMMAR[L] = [set().union(*map(pairs, col)) for col in TAB[L]]
    old = json.load(open(out.parent / "t467" / "t467.json"))
    pool = multiprocessing.get_context("fork").Pool(2)
    md = ["## T498: the sheet of word parts mutated from its previous version at each new quire", "",
          "Sheets: " + "; ".join(f"{L}: {len(BOUNDS[L]) + 1}" for L in "AB") + ". Voynich drift: " +
          "; ".join(f"{L}: rho {TV[L]['drift'][0]:+.3f}, p {TV[L]['drift'][1]:.3f}" for L in "AB") +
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
        (out / "t498.md").write_text("\n".join(md) + "\n"); json.dump(res, open(out / "t498.json", "w"), indent=1)
        sys.exit()

    print("\n".join(md))
    emit("", "### Controls", "")
    timm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    TM = {L: T4.measures(TW.pour(timm, V[L]), T4.SEED) for L in "AB"}
    tm = {L: len(T4.misses(TM[L], TV[L])) for L in "AB"}; c1 = tm == {"A": 7, "B": 4}
    emit(f"1. Harness: Timm misses {tm['A']} in A and {tm['B']} in B: {'pass' if c1 else 'FAIL'}")
    off = {L: setting("mutation", L, 0) for L in "AB"}
    want = {"A": old["grid"]["A_s04_jump_j050"]["seeds"], "B": old["heldout"]["seeds"]}
    got = {L: [len(x["miss"]) for x in off[L]] for L in "AB"}
    files = [(out.parent / "t467" / f"{T7.name(L, S, MOVE, J, False, seed)}.lines.jsonl", x)
             for L in "AB" for seed, x in zip(SEEDS, off[L])]
    files = [(f, x) for f, x in files if f.exists()]
    same = sum(f.read_bytes() == T9.text(x["T"]).encode() for f, x in files); c2 = got == want and same == len(files) == 6
    emit(f"2. r = 0 against T467: misses A {got['A']} (T467 {want['A']}), B {got['B']} (T467 {want['B']}); "
         f"{same} of {len(files)} saved texts byte-identical: {'pass' if c2 else 'FAIL'}")
    ctl = {r: rhos(setting("control", "A", r)) for r in R_VALUES}
    passed = [r for r in R_VALUES if sum(v > .15 for v in ctl[r]["rho"]) >= 4]
    c3 = all(g["legal"] for g in ctl.values()) and all(x["legal"] for x in off["A"] + off["B"])
    emit(f"3. Legality, each word on the sheet in use (control runs): {'pass' if c3 else 'FAIL'}")
    emit(f"4. Progressive sheets make drift, A (rho > .15 in at least 4 of 5 seeds): at r = "
         f"{', '.join(map(str, passed)) or 'no grid value'}: {'pass' if passed else 'FAIL'}")
    emit("", "### Positive control: progressive sheets, A layout", "", *HEAD, *(rho_row(r, g) for r, g in ctl.items()))
    res.update(control={str(r): g for r, g in ctl.items()}, off={L: T9.summary(off[L]) for L in "AB"})
    if not (c1 and c2 and c3 and passed): finish("control-failed")

    runsA = {r: setting("mutation", "A", r) for r in R_VALUES}
    grid = {r: T9.summary(x) for r, x in runsA.items()}
    ok = [r for r in R_VALUES if grid[r]["matched"] >= 3]
    best = (min(ok, key=lambda r: (grid[r]["median"], grid[r]["mean"], grid[r]["dist"])) if ok else
            max(R_VALUES, key=lambda r: statistics.median(grid[r]["rho"])))
    res.update(grid={str(r): g for r, g in grid.items()}, matching=ok, chosen=best)
    emit("", "### Mutation text, grid on A (r = 0 is the T467 control)", "", *T9.HEAD,
         T9.grow(0, res["off"]["A"]), *(T9.grow(r, g) for r, g in grid.items()))
    emit("", f"r values whose drift matches in A: {', '.join(map(str, ok)) or 'none'}. " +
         (f"Chosen: r = {best}." if ok else f"Shown for description only: r = {best}; B is not scored."))
    shown = {"A": runsA[best]}
    held = None
    if ok:
        shown["B"] = setting("mutation", "B", best); held = res["heldout"] = T9.summary(shown["B"])
        res["heldout_traits"] = [x["r"] for x in shown["B"]]
        emit("", "### Held-out B", "", *T9.HEAD, T9.grow(0, res["off"]["B"]), T9.grow(best, held))
    res["traits_A"] = [x["r"] for x in shown["A"]]
    for L, runs in shown.items():
        for seed, x in zip(SEEDS, runs): (out / f"{T9.name(L, best, seed).replace('q_', 'mut_')}.lines.jsonl").write_text(T9.text(x["T"]))
    for L, runs in shown.items():
        g = grid[best] if L == "A" else held
        emit("", f"### Layout {L}, seed 455" + (" (held out)" if L == "B" else ""), "")
        emit(*TW.trait_table([(f"Voynich {L}", TV[L]), (f"r = {best}", runs[0]["r"]), ("r = 0 (T467)", off[L][0]["r"]),
                              ("Timm", TM[L])], TV[L]))
        emit("", f"Times each trait is missed (of 5 seeds) at r = {best}: " +
             ", ".join(f"{SC.LABEL[k]} {v}" for k, v in g["missed"].items() if v) + ".")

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
    emit("", f"Legality, all mutation runs: {legal}")
    finish("control-failed" if not legal else "refuted" if not ok else
           "favored" if held["matched"] >= 3 and grid[best]["median"] <= 3 and held["median"] <= 4 else "undecided")
