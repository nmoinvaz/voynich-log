"""T514: T503's text with once-only slips at the pen, never written on the sheet. Plan and rules: results/t514/plan.md.
Usage: PYTHONHASHSEED=0 t514_pen_slips.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import gates as G  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402
import t455_table_walk as TW  # noqa: E402
import t487_sheet_revision as T9  # noqa: E402
import t498_sheet_mutate as T8  # noqa: E402
import t503_sheet_common as C  # noqa: E402
import t506_quire_stock as Q  # noqa: E402

R, V_VALUES, FRESH = .2, (.03, .06, .1, .15, .2), range(460, 465)
SEEDS = T8.SEEDS
V, TV, TAB, SUITS, BOUNDS, GRAMMAR = T8.V, T8.TV, T8.TAB, T8.SUITS, T8.BOUNDS, T8.GRAMMAR
BASE = {}


def base(job):
    """T503's text at r 0.2."""
    L, seed = job
    return C.run(("common", L, R, seed))["T"]


def grammatical(w, grammar):
    ok = lambda part, k: T8.pairs(part) <= grammar[k]
    return any(ok(w[:i], 0) and ok(w[i:j], 1) and ok(w[j:], 2) for i in range(len(w) + 1) for j in range(i, len(w) + 1))


def split(w, grammar):
    """The word's parts as parts() cuts them, or the first cut legal under the columns when that one is not."""
    ok = lambda cut: all(T8.pairs(p) <= g for p, g in zip(cut, grammar))
    cut = TW.parts(w)
    if ok(cut): return cut
    return next(c for i in range(len(w) + 1) for j in range(i, len(w) + 1) if ok(c := (w[:i], w[i:j], w[j:])))


def slip(w, grammar, rnd):
    """w with one glyph of one part wrong, or None when no part has a legal edit."""
    parts = split(w, grammar); found = []
    for k, part in enumerate(parts):
        rest = sum(len(p) for p in parts) - len(part)
        new = [e for e in T8.edits(part, grammar[k]) if e or rest]
        if new: found.append((k, new))
    if not found: return None
    k, new = rnd.choice(found)
    return sum((*parts[:k], rnd.choice(new), *parts[k + 1:]), ())


def slipped(T, v, seed, grammar):
    """The written text, and the (intended, written) pairs."""
    hit, rnd = random.Random(f"t514-hit-{seed}"), random.Random(f"t514-{seed}"); made = []

    def write(w):
        if hit.random() >= v: return w
        new = slip(tuple(w), grammar, rnd)
        if new is None: return w
        made.append((tuple(w), new)); return new

    return [[[[write(w) for w in ln] for ln in para] for para in pg] for pg in T], made


def run(job):
    L, v, seed = job
    T, made = slipped(BASE[L, seed], v, seed, GRAMMAR[L])
    legal = all(a != b and grammatical(b, GRAMMAR[L]) for a, b in made)
    m = T4.measures(T, T4.SEED); n = len(SC.words(T))
    return dict(T=T, r=m, drift=m["drift"], miss=T4.misses(m, TV[L]), dist=TW.distance(m, TV[L]), legal=legal,
                types=m["types"], singles=G.singleton_share(TW.flat(T)), slips=len(made) / n,
                stock=Q.stock(SC.words(T), BOUNDS[L]))


def summary(runs):
    return dict(T9.summary(runs), types=[x["types"] for x in runs], singles=[x["singles"] for x in runs],
                slips=[x["slips"] for x in runs], stock=[x["stock"] for x in runs])


def name(L, v, seed):
    return f"common_r{round(R * 100):03d}_v{round(v * 100):03d}_{L}_seed{seed}"


def med(x):
    return statistics.median(x)


def pool():
    return multiprocessing.get_context("fork").Pool(2)


def build(L, seeds):
    with pool() as p: BASE.update(zip([(L, s) for s in seeds], p.map(base, [(L, s) for s in seeds], chunksize=1)))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    for L in "AB":
        V[L] = SC.structure(L); TV[L] = T4.measures(V[L], T4.SEED); TAB[L] = TW.table(SC.words(V[L]))
        SUITS[L] = T9.suits(L); BOUNDS[L] = T9.bounds(L)
        GRAMMAR[L] = [set().union(*map(T8.pairs, col)) for col in TAB[L]]
    md = ["## T514: once-only slips at the pen, never written on the sheet", "",
          "T503 at r = 0.2; each word slips by one glyph with probability v."]
    res = dict(voynich=TV)

    def emit(*lines):
        md.extend(lines); print("\n".join(lines), flush=True)

    def setting(L, v, seeds=SEEDS):
        with pool() as p: runs = p.map(run, [(L, v, s) for s in seeds], chunksize=1)
        print(L, v, [round(x["singles"], 3) for x in runs], [round(x["types"]) for x in runs],
              [len(x["miss"]) for x in runs], file=sys.stderr, flush=True)
        return runs

    def finish(verdict):
        emit("", f"Verdict: {verdict}"); res["verdict"] = verdict
        (out / "t514.md").write_text("\n".join(md) + "\n"); json.dump(res, open(out / "t514.json", "w"), indent=1)
        sys.exit()

    print("\n".join(md))
    emit("", "### Controls", "")
    timm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    TM = {L: T4.measures(TW.pour(timm, V[L]), T4.SEED) for L in "AB"}
    tm = {L: len(T4.misses(TM[L], TV[L])) for L in "AB"}; c1 = tm == {"A": 7, "B": 4}
    emit(f"1. Harness: Timm misses {tm['A']} in A and {tm['B']} in B: {'pass' if c1 else 'FAIL'}")
    for L in "AB": build(L, SEEDS)
    off = {L: setting(L, 0) for L in "AB"}
    same = sum((out.parent / "t503" / f"common_r020_{L}{'' if s == SEEDS[0] else f'_seed{s}'}.lines.jsonl").read_bytes() ==
               T9.text(x["T"]).encode() for L in "AB" for s, x in zip(SEEDS, off[L])); c2 = same == 10
    emit(f"2. v = 0 against T503: {same} of 10 saved texts byte-identical: {'pass' if c2 else 'FAIL'}")
    runsA = {v: setting("A", v) for v in V_VALUES}
    c3 = all(x["legal"] for g in runsA.values() for x in g)
    emit(f"3. Every slipped word differs and is legal under the column grammar, A grid: {'pass' if c3 else 'FAIL'}")
    res.update(off={L: summary(off[L]) for L in "AB"})
    if not (c1 and c2 and c3): finish("control-failed")

    real = {L: G.singleton_share(TW.flat(V[L])) for L in "AB"}; res["singles"] = real

    def gap(g, L):
        return (med(g["singles"]) - real[L]) / real[L]

    def tgap(g, L):
        return (med(g["types"]) - TV[L]["types"]) / TV[L]["types"]

    grid = {v: summary(x) for v, x in runsA.items()}
    near = [v for v in V_VALUES if abs(gap(grid[v], "A")) <= .1]
    both = [v for v in near if abs(tgap(grid[v], "A")) <= .25]
    best = (min(both or near, key=lambda v: (grid[v]["median"], grid[v]["mean"], abs(gap(grid[v], "A")))) if near else
            min(V_VALUES, key=lambda v: abs(gap(grid[v], "A"))))
    build("B", FRESH)
    runsB = setting("B", best, FRESH); zeroB = summary(setting("B", 0, FRESH)); held = summary(runsB)
    c3b = held["legal"]
    res.update(grid={str(v): g for v, g in grid.items()}, near=near, both=both, chosen=best, heldout=held,
               heldout_off=zeroB, traits_A=[x["r"] for x in runsA[best]], heldout_traits=[x["r"] for x in runsB])

    head = ["| v | Words slipped | Singletons | Gap | Types per 10k | Gap | Drift rho, median | Drift matched | "
            "Traits missed | Median | Mean |", "|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|"]

    def row(v, g, L):
        return (f"| {v} | {med(g['slips']):.1%} | {med(g['singles']):.3f} | {gap(g, L):+.1%} | {med(g['types']):,.0f} | "
                f"{tgap(g, L):+.1%} | {med(g['rho']):+.3f} | {g['matched']} of 5 | {' '.join(map(str, g['seeds']))} | "
                f"{g['median']} | {g['mean']:.1f} |")

    emit("", f"### Grid on A (Voynich singletons {real['A']:.3f}, types {TV['A']['types']:,.0f}; v = 0 is T503)", "", *head,
         row(0, res["off"]["A"], "A"), *(row(v, g, "A") for v, g in grid.items()))
    emit("", f"v within 10% on singletons: {', '.join(map(str, near)) or 'none'}; also within 25% on types: "
             f"{', '.join(map(str, both)) or 'none'}. Chosen: v = {best}.")
    emit("", f"### Held-out B, seeds 460-464 (Voynich singletons {real['B']:.3f}, types {TV['B']['types']:,.0f})", "", *head,
         row(0, zeroB, "B"), row(best, held, "B"), "", f"Legality, held-out slips: {'pass' if c3b else 'FAIL'}")

    shown = {"A": (runsA[best], SEEDS, grid[best]), "B": (runsB, FRESH, held)}
    offs = {"A": res["off"]["A"], "B": zeroB}
    for L, (runs, seeds, g) in shown.items():
        for seed, x in zip(seeds, runs):
            stem = out / name(L, best, seed)
            Path(f"{stem}.lines.jsonl").write_text(T9.text(x["T"]))
            Path(f"{stem}.layout.json").write_text(json.dumps([[[len(ln) for ln in p] for p in pg] for pg in x["T"]]) + "\n")
        emit("", f"### Layout {L}, seed {seeds[0]}" + (" (held out)" if L == "B" else ""), "")
        emit(*TW.trait_table([(f"Voynich {L}", TV[L]), (f"v = {best}", runs[0]["r"]), ("v = 0 (T503)", off[L][0]["r"]),
                              ("Timm", TM[L])], TV[L]))
        emit("", f"Times each trait is missed (of 5 seeds) at v = {best}: " +
             ", ".join(f"{SC.LABEL[k]} {v}" for k, v in g["missed"].items() if v) + ".")

    emit("", f"### Quire word stock at v = {best} (T506 traits on the written text, medians of 5 seeds)", "",
         "| Text | Types per quire, first 1,000 tokens | Rho | Seeds that fall | New share |", "|---|---|---:|---:|---:|")
    for L, (_, _, g) in shown.items():
        for label, x in ((f"Voynich {L}", [Q.stock(SC.words(V[L]), BOUNDS[L])]), (f"v = {best} {L}", g["stock"]),
                         (f"v = 0 {L}", offs[L]["stock"])):
            falls = f"{sum(s['falls'] for s in x)} of {len(x)}" if L == "A" else "abstain"
            emit(f"| {label} | {' '.join(f'{med(c):g}' for c in zip(*(s['types'] for s in x)))} | "
                 f"{med([s['rho'] for s in x]):+.2f} | {falls} | {med([s['new'] for s in x]):.3f} |")

    emit("", "### Gates (descriptive, equal token counts, seed 455 for A, 460 for B)", "",
         "| Text | Tokens | Edge excess (bits) | Singleton share | h2 (bits) |", "|---|---:|---:|---:|---:|")
    gates = res["gates"] = {}
    zero = {"A": off["A"][0]["T"], "B": BASE["B", FRESH[0]]}
    for L, (runs, _, _) in shown.items():
        texts = [(f"Voynich {L}", V[L]), (f"v = {best} {L}", runs[0]["T"]), (f"v = 0 {L}", zero[L])]
        n = min(len(SC.words(T)) for _, T in texts)
        for label, T in texts:
            c = G.first(TW.flat(T), n)
            x = gates[label] = dict(tokens=n, excess=G.edge_excess(c), singles=G.singleton_share(c), h2=G.h2(c))
            emit(f"| {label} | {n:,} | {x['excess']:.3f} | {x['singles']:.3f} | {x['h2']:.3f} |")

    finish("control-failed" if not c3b else "refuted" if not both else
           "favored" if best in both and grid[best]["median"] <= 3 and held["median"] <= 2 else "undecided")
