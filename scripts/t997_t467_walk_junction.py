"""T467: the T455 table walk with the prefix finger set by the glyph just written. Plan and rules: results/t467/plan.md.
Usage: t467_walk_junction.py REPO BIBLES WORK DL OUTDIR"""
import collections, json, multiprocessing, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import gates as G  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402
import t455_table_walk as TW  # noqa: E402

SEEDS = TW.SEEDS
J_VALUES, S_VALUES, MOVES = (.25, .5, 1.0), (.2, .4, .6, .8), ("jump", "slide")
ONE_J = (0, .25, .5, 1.0)
V, TV, TAB, LINK = {}, {}, {}, {}


def head(w):
    p = TW.parts(w)[0]; return p[0] if p else ""


def chart(T, prefixes):
    """For each last glyph, the prefix rows whose first glyph follows it more often than usual."""
    pairs = [(a[-1], head(b)) for ln in TW.flat(T) for a, b in zip(ln, ln[1:])]
    base = collections.Counter(h for _, h in pairs); after = collections.defaultdict(collections.Counter)
    for g, h in pairs: after[g][h] += 1
    out, shown = {}, {}
    for g, c in sorted(after.items()):
        n = sum(c.values())
        if n < 20: continue
        suits = {h for h in c if c[h] / n > base[h] / len(pairs)}
        rows = [r for r, p in enumerate(prefixes) if (p[0] if p else "") in suits]
        if rows: out[g] = rows; shown[g] = sorted({prefixes[r][0] if prefixes[r] else "empty" for r in rows}), len(rows)
    return out, shown


def compose(tab, n, s, move, seed, j=0, link=None, skel=None, scale=None, one=False):
    """T455's walk. With skel the words are wrapped as they are written; returns (words, line starts)."""
    rnd = random.Random(seed); side = random.Random(f"t467-{seed}")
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
        k = rnd.randrange(len(tab)) if one else None
        for i in range(len(tab)):
            if one:
                if i != k: continue
            elif rnd.random() < s: continue
            if move == "jump": row[i] = rnd.randrange(TW.ROWS)
            else: row[i] = (row[i] + rnd.choice((-1, 1)) * (1 if move == "step" else rnd.randint(1, 10))) % TW.ROWS
        new_para = skel is not None and left == 0
        if j and out and not new_para and side.random() < j and out[-1][-1] in link:
            row[0] = side.choice(link[out[-1][-1]])
        w = word()
        if j and new_para: w = fresh()
        if not w: continue
        if skel is not None:
            if new_para: (left, width), cl = next(widths), 0
            over = not new_para and cl + len(w) > width
            if j and over: w = fresh()
            if new_para or over: starts.append(len(out)); cl = 0
            cl += len(w); left -= 1
        out.append(w)
    return out, starts


def lay(ws, sk, starts):
    """Pages of paragraphs of lines, cut where the walk broke them."""
    T, i, starts = [], 0, set(starts)
    for skel in sk:
        pg = []
        for cnt, _ in skel:
            lines = []
            for k in range(i, i + cnt):
                if k in starts: lines.append([])
                lines[-1].append(ws[k])
            pg.append(lines); i += cnt
        T.append(pg)
    return T


def run(job):
    """job: (section, s, move, j, one finger per word, seed)."""
    L, s, move, j, one, seed = job
    sk = SC.skeleton(V[L]); n = sum(c for pg in sk for c, _ in pg); link = LINK[L][0]
    pilot = compose(TAB[L], n, s, move, seed, j, link, one=one)[0]
    scale = SC.mean_len(pilot[:20000]) / SC.mean_len(SC.words(V[L]))
    ws, starts = compose(TAB[L], n, s, move, seed, j, link, sk, scale, one)
    T = lay(ws, sk, starts)
    if not j: assert T == SC.wrap_into(ws, sk, scale)
    r = T4.measures(T, T4.SEED)
    return dict(T=T, r=r, miss=T4.misses(r, TV[L]), dist=TW.distance(r, TV[L]), legal=TW.legal(TAB[L], ws),
                edge=G.edge_excess(TW.flat(T)))


def name(L, s, move, j, one=False, seed=SEEDS[0]):
    st = "one" if one else f"s{int(s * 10):02d}"
    return f"{L}_{st}_{move}_j{int(j * 100):03d}" + ("" if seed == SEEDS[0] else f"_seed{seed}")


def summary(runs):
    return dict(TW.summary(runs), edge=[x["edge"] for x in runs])


def order(g):
    return g["median"], g["mean"], g["dist"]


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    for L in "AB":
        V[L] = SC.structure(L); TV[L] = T4.measures(V[L], T4.SEED); TAB[L] = TW.table(SC.words(V[L]))
        LINK[L] = chart(V[L], TAB[L][0])
    old = json.load(open(out.parent / "t455" / "t455.json"))
    pool = multiprocessing.get_context("fork").Pool(2)
    md = ["## T467: the table walk with the prefix finger set by the glyph just written", ""]

    def emit(*lines):
        md.extend(lines); print("\n".join(lines), flush=True)

    def setting(L, s, move, j, one=False, save_all=False):
        runs = pool.map(run, [(L, s, move, j, one, seed) for seed in SEEDS], chunksize=1)
        for seed, x in zip(SEEDS, runs):
            if save_all or seed == SEEDS[0]: TW.save(x["T"], out / f"{name(L, s, move, j, one, seed)}.lines.jsonl")
        print(name(L, s, move, j, one), [len(x["miss"]) for x in runs], file=sys.stderr, flush=True)
        return runs

    print(md[0])
    emit("", "### The chart (after this glyph: suiting prefix heads, rows of 200)", "")
    for L in "AB":
        emit(f"- {L}: " + "; ".join(f"{g} -> {' '.join(h)} ({k})" for g, (h, k) in LINK[L][1].items()))

    emit("", "### Controls", "")
    timm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    TM = {L: T4.measures(TW.pour(timm, V[L]), T4.SEED) for L in "AB"}
    tm = {L: len(T4.misses(TM[L], TV[L])) for L in "AB"}; c1 = tm == {"A": 7, "B": 4}
    emit(f"1. Harness: Timm misses {tm['A']} in A and {tm['B']} in B: {'pass' if c1 else 'FAIL'}")
    off = {L: setting(L, .6, "jump", 0, save_all=True) for L in "AB"}
    want = {"A": old["grid"]["A_s06_jump"]["seeds"], "B": old["heldout"]["seeds"]}
    got = {L: [len(x["miss"]) for x in off[L]] for L in "AB"}
    same = {L: (out / f"{name(L, .6, 'jump', 0)}.lines.jsonl").read_bytes() ==
            (out.parent / "t455" / f"{TW.name(L, .6, 'jump')}.lines.jsonl").read_bytes() for L in "AB"}
    c2 = got == want and all(same.values())
    emit(f"2. j = 0 against T455 (s = .6, jump): misses A {got['A']} (T455 {want['A']}), B {got['B']} (T455 {want['B']}); "
         f"seed 455 texts byte-identical A {same['A']}, B {same['B']}: {'pass' if c2 else 'FAIL'}")
    full = setting("A", .6, "jump", 1.0)
    lo, hi = min(x["edge"] for x in full), max(x["edge"] for x in off["A"]); c3 = lo > hi
    emit(f"3. The habit couples edges: A edge MI excess at j = 1 {', '.join(f'''{x['edge']:+.3f}''' for x in full)}; "
         f"at j = 0 {', '.join(f'''{x['edge']:+.3f}''' for x in off['A'])} (Voynich {G.edge_excess(TW.flat(V['A'])):+.3f}): "
         f"{'pass' if c3 else 'FAIL'}")
    c4 = all(x["legal"] for x in off["A"] + off["B"] + full)
    emit(f"4. Legality, control runs: {'pass' if c4 else 'FAIL'}")
    if not (c1 and c2 and c3 and c4):
        emit("", "Verdict: control-failed"); (out / "t467.md").write_text("\n".join(md) + "\n"); sys.exit()

    grid, first = {}, {}
    for j in J_VALUES:
        for s in S_VALUES:
            for move in MOVES:
                runs = setting("A", s, move, j)
                grid[s, move, j] = summary(runs); first[s, move, j] = runs[0]["r"]
    best = min(grid, key=lambda k: order(grid[k])); s, move, j = best
    runs = setting("B", s, move, j, save_all=True); held = summary(runs)
    legal = held["legal"] and all(g["legal"] for g in grid.values())
    verdict = ("control-failed" if not legal else "favored" if held["median"] <= 3 else
               "refuted" if held["median"] >= 8 else "undecided")

    head_ = ["| j | s | Move | Seeds 455-459 | Median | Mean | Distance (bands) | Edge MI excess | Near-repeat excess |",
             "|---:|---:|---|---|---:|---:|---:|---:|---:|"]

    def grow(j, s, m, g):
        return (f"| {j} | {s} | {m} | {' '.join(map(str, g['seeds']))} | {g['median']} | {g['mean']:.1f} | {g['dist']:.2f} | "
                f"{statistics.mean(g['edge']):+.3f} | {statistics.mean(g['near']):+.1%} |")

    emit("", f"Legality, all grid and held-out runs: {legal}", "", "### Grid on A (traits missed of 12, 5 seeds)", "", *head_)
    for (a, m, k), g in grid.items(): emit(grow(k, a, m, g))
    emit("", f"Chosen on A: j = {j}, s = {s}, {move}.", "", "### Chosen setting, seed 455", "", "Layout A:", "")
    emit(*TW.trait_table([("Voynich A", TV["A"]), ("Walk with chart", first[best]), ("j = 0 (T455)", off["A"][0]["r"]),
                          ("Timm", TM["A"])], TV["A"]))
    emit("", "Layout B (held out):", "")
    emit(*TW.trait_table([("Voynich B", TV["B"]), ("Walk with chart", runs[0]["r"]), ("j = 0 (T455)", off["B"][0]["r"]),
                          ("Timm", TM["B"])], TV["B"]))
    emit("", f"Held-out B, misses over seeds 455-459: {' '.join(map(str, held['seeds']))}; median {held['median']}.",
         "Times each trait is missed in B (of 5): " + ", ".join(f"{SC.LABEL[k]} {v}" for k, v in held["missed"].most_common()) + ".")

    emit("", "### Gates (descriptive, equal token counts, seed 455)", "",
         "| Text | Tokens | Edge MI (bits) | Edge excess (bits) | Singleton share | h2 (bits) |", "|---|---:|---:|---:|---:|---:|")
    gates = {}
    for L, gen in (("A", None), ("B", runs[0])):
        T = gen["T"] if gen else run((L, s, move, j, False, SEEDS[0]))["T"]
        vl, gl = TW.flat(V[L]), TW.flat(T); n = min(sum(map(len, vl)), sum(map(len, gl)))
        for label, lines in ((f"Voynich {L}", vl), (f"Walk with chart {L}", gl)):
            c = G.first(lines, n)
            g = gates[label] = dict(tokens=n, edge=G.edge_mi(c), excess=G.edge_excess(c), singles=G.singleton_share(c), h2=G.h2(c))
            emit(f"| {label} | {n:,} | {g['edge']:.3f} | {g['excess']:.3f} | {g['singles']:.3f} | {g['h2']:.3f} |")
    emit("", f"Verdict: {verdict}")

    arm = {}
    for k in ONE_J:
        for m in MOVES: arm[m, k] = summary(setting("A", 0, m, k, one=True))
    am, aj = min(arm, key=lambda k: order(arm[k]))
    aruns = setting("B", 0, am, aj, one=True, save_all=True); aheld = summary(aruns)
    emit("", "### Exploratory: one finger moves per word (outside the rule)", "", *head_)
    for (m, k), g in arm.items(): emit(grow(k, "one", m, g))
    emit("", f"Best on A: j = {aj}, {am}. B misses over seeds 455-459: {' '.join(map(str, aheld['seeds']))}; median {aheld['median']}.",
         "Times each trait is missed in B (of 5): " + ", ".join(f"{SC.LABEL[k]} {v}" for k, v in aheld["missed"].most_common()) + ".",
         f"Legality: {aheld['legal'] and all(g['legal'] for g in arm.values())}.", "")
    emit(*TW.trait_table([("Voynich B", TV["B"]), ("One finger", aruns[0]["r"])], TV["B"]))

    (out / "t467.md").write_text("\n".join(md) + "\n")
    json.dump(dict(voynich=TV, timm=TM, off={L: summary(off[L]) for L in "AB"},
                   grid={name("A", a, m, k): g for (a, m, k), g in grid.items()}, chosen=dict(s=s, move=move, j=j), heldout=held,
                   heldout_traits=[x["r"] for x in runs], gates=gates, verdict=verdict,
                   arm={name("A", 0, m, k, True): g for (m, k), g in arm.items()},
                   arm_chosen=dict(move=am, j=aj), arm_heldout=aheld), open(out / "t467.json", "w"), indent=1)
