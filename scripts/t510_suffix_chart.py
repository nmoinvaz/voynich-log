"""T510: T501's sheet walk with a chart from the last suffix part to the next core part, used after a written prefix.
Plan: results/t510/plan.md.
Usage: t510_suffix_chart.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import scorecard as SC  # noqa: E402
import gates as G  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402
import t455_table_walk as TW  # noqa: E402
import t461_naibbe_state as N  # noqa: E402
import t467_walk_junction as W  # noqa: E402
import t486_walk_unfitted as U  # noqa: E402

SEEDS, CHART, S, MOVE = TW.SEEDS, "r4", .05, "jump"
J = {"A": .15, "B": .35}
KS = [0, .25, .5, .75, 1]
CHART_ROWS = {}  # id(sheet) -> {suffix part: core row}
K = [0]


def core_chart(tabs):
    """Each ending names the core on a random row of sheet A's core column."""
    ends = sorted({e for t in tabs.values() for e in t[2] if e})
    return {e: tabs["A"][1][random.Random("t510-" + ".".join(e)).randrange(TW.ROWS)] for e in ends}


def compose(tab, n, s, move, seed, j=0, link=None, skel=None, scale=None, one=False):
    """W.compose with jumps only, plus the suffix-part to core-part chart followed with probability K."""
    rnd = random.Random(seed); side = random.Random(f"t467-{seed}"); habit = random.Random(f"t510-{seed}"); chart = CHART_ROWS[id(tab)]
    row = [rnd.randrange(TW.ROWS) for _ in tab]; out, starts = [], []
    widths = iter([(cnt, w * scale) for sk in skel for cnt, w in sk]) if skel else None
    left, width, cl, last = 0, 0, 0, None

    def word():
        return sum((c[r] for c, r in zip(tab, row)), ())

    def fresh():
        while True:
            row[0] = side.randrange(TW.ROWS)
            if word(): return word()

    while len(out) < n:
        for i in range(len(tab)):
            if rnd.random() < s: continue
            row[i] = rnd.randrange(TW.ROWS)
        new_para = skel is not None and left == 0
        if j and out and not new_para and side.random() < j and out[-1][-1] in link:
            row[0] = side.choice(link[out[-1][-1]])
        linked = bool(K[0]) and last in chart and not new_para and bool(tab[0][row[0]]) and habit.random() < K[0]
        if linked: row[1] = chart[last]
        w = word()
        if j and new_para: w = fresh()
        if not w: continue
        if skel is not None:
            if new_para: (left, width), cl = next(widths), 0
            over = not new_para and cl + len(w) > width
            if over and linked: row[1] = habit.randrange(TW.ROWS); w = word()
            if j and over: w = fresh()
            if new_para or over: starts.append(len(out)); cl = 0
            cl += len(w); left -= 1
        out.append(w); last = tab[2][row[2]]
    return out, starts


W.compose = compose


def run(job):
    """job: (section, k, seed)."""
    L, k, seed = job
    K[0] = k
    x = W.run((L, S, MOVE, J[L], False, seed))
    x["gate"] = N.gate(x["T"])
    return x


def stem(k):
    return f"k{int(round(k * 100)):03d}"


def filename(k, L, seed):
    return f"{stem(k)}_{L}" + ("" if seed == SEEDS[0] else f"_seed{seed}") + ".lines.jsonl"


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]).resolve(); out.mkdir(parents=True, exist_ok=True)
    for L in "AB":
        W.V[L] = SC.structure(L); W.TV[L] = T4.measures(W.V[L], T4.SEED); W.TAB[L] = TW.table(SC.words(W.V[L]))
    rows_a, shown = U.unfitted(W.TAB["A"], CHART)
    on_b = {g: [r for r, p in enumerate(W.TAB["B"][0]) if (p[0] if p else "empty") == h] for g, (h, _) in shown.items()}
    W.LINK["A"] = rows_a, shown
    W.LINK["B"] = {g: r for g, r in on_b.items() if r}, None
    E = {L: G.edge_excess(TW.flat(W.V[L])) for L in "AB"}
    TARGET = {L: dict(wordmi=W.TV[L]["wordmi"], near=W.TV[L]["near"]) for L in "AB"}
    VG = {L: N.gate(W.V[L]) for L in "AB"}
    NAMED = core_chart(W.TAB)
    for L in "AB":
        CHART_ROWS[id(W.TAB[L])] = {e: W.TAB[L][1].index(c) for e, c in NAMED.items() if c in W.TAB[L][1]}
    pool = multiprocessing.get_context("fork").Pool(2)
    md = ["## T510: a chart from suffix part to core part, used only after a written prefix", ""]

    def emit(*lines):
        md.extend(lines); print("\n".join(lines), flush=True)

    def write():
        (out / "t510.md").write_text("\n".join(md) + "\n")

    def five(L, k):
        runs = pool.map(run, [(L, k, seed) for seed in SEEDS], chunksize=1)
        print(L, k, [len(x["miss"]) for x in runs], [round(x["r"]["wordmi"], 3) for x in runs],
              [round(x["r"]["near"], 3) for x in runs], file=sys.stderr, flush=True)
        return runs

    def med(xs):
        return statistics.median(xs)

    def off(x, v):
        return (x - v) / v

    def show(c):
        return "".join(c) or "(none)"

    def stats(runs, L):
        edge = med(x["edge"] for x in runs)
        r = dict(seeds=[len(x["miss"]) for x in runs], misses=med(len(x["miss"]) for x in runs),
                 edge=edge, edges=[x["edge"] for x in runs], edge_ok=abs(off(edge, E[L])) <= .25, gate={k: med(x["gate"][k] for x in runs) for k in runs[0]["gate"]},
                 missed={k: sum(k in x["miss"] for x in runs) for k in T4.KEYS}, traits=[x["r"] for x in runs])
        for t, v in TARGET[L].items():
            xs = [x["r"][t] for x in runs]
            r.update({t: med(xs), t + "s": xs, t + "_ok": abs(off(med(xs), v)) <= .25})
        return r

    def cells(a, L):
        return " | ".join(f"{a[t]:{f}}{' ✓' if a[t + '_ok'] else ' ✗'} | {off(a[t], v):+.1%}"
                          for t, f, v in (("wordmi", "+.3f", TARGET[L]["wordmi"]), ("near", "+.1%", TARGET[L]["near"]),
                                          ("edge", "+.3f", E[L])))

    COLS = "Word-pair MI excess | Off Voynich | Near-repeat excess | Off Voynich | Edge excess | Off Voynich"
    RULE = "---:|" * 6
    print(md[0])
    top = sorted({e for t in W.TAB.values() for e in t[2] if e}, key=lambda e: (-W.TAB["A"][2].count(e), e))[:12]
    emit("", f"### The core chart: {len(NAMED)} endings; the 12 filling most rows of sheet A", "",
         "| Ending | Core | Ending rows A | Core rows A | Core rows B |", "|---|---|---:|---:|---:|",
         *(f"| {show(e)} | {show(NAMED[e])} | {W.TAB['A'][2].count(e)} | {W.TAB['A'][1].count(NAMED[e])} | "
           f"{W.TAB['B'][1].count(NAMED[e])} |" for e in top))
    emit("", "; ".join(f"Sheet {L}: {sum(e in CHART_ROWS[id(W.TAB[L])] for e in W.TAB[L][2])} of {sum(map(bool, W.TAB[L][2]))} "
                       "rows with an ending have a usable entry" for L in "AB") + ".")
    emit("", "### Controls", "")
    ref = out.parent / "t501"
    base = {L: five(L, 0) for L in "AB"}
    c1 = True
    for L in "AB":
        same = sum(U.dumps(x["T"]).encode() == (ref / (f"indep_s05_{L}" + ("" if seed == SEEDS[0] else f"_seed{seed}")
                   + ".lines.jsonl")).read_bytes() for seed, x in zip(SEEDS, base[L]))
        c1 &= same == len(SEEDS)
        emit(f"1{L}. k 0, layout {L}: {same} of {len(SEEDS)} texts byte-identical to T501's: "
             f"{'pass' if same == len(SEEDS) else 'FAIL'}")
    c2 = all(x["legal"] for L in "AB" for x in base[L])
    emit(f"2. Legality, 10 control runs: {'pass' if c2 else 'FAIL'}")
    if not (c1 and c2):
        emit("", "Verdict: control-failed"); write(); sys.exit()
    grid = {k: base["A"] if k == 0 else five("A", k) for k in KS}
    c3 = all(x["legal"] for r in grid.values() for x in r)
    emit(f"2. Legality, {5 * len(KS)} grid runs on A: {'pass' if c3 else 'FAIL'}")
    if not c3:
        emit("", "Verdict: control-failed"); write(); sys.exit()

    A = {k: stats(r, "A") for k, r in grid.items()}
    emit("", "### Grid on A, medians of seeds 455-459", "",
         f"Voynich A: word-pair MI excess {TARGET['A']['wordmi']:+.3f}, near-repeat excess {TARGET['A']['near']:+.1%}, "
         f"edge excess {E['A']:+.3f}.", "", f"| k | Misses per seed | Median | {COLS} |", f"|---:|---|---:|{RULE}")
    for k, a in A.items():
        emit(f"| {k} | {' '.join(map(str, a['seeds']))} | {a['misses']} | {cells(a, 'A')} |")

    both = [k for k in KS if A[k]["wordmi_ok"] and A[k]["edge_ok"]]
    closest = lambda k: (abs(off(A[k]["wordmi"], TARGET["A"]["wordmi"])), A[k]["misses"])
    best = min(both or KS, key=closest)
    runs = {"A": grid[best], "B": base["B"] if best == 0 else five("B", best)}
    res = {L: stats(runs[L], L) for L in "AB"}
    legal = all(x["legal"] for x in runs["B"])
    if not legal:
        emit("", "Legality, B runs: FAIL", "", "Verdict: control-failed"); write(); sys.exit()
    for L in "AB":
        for seed, x in zip(SEEDS, runs[L]):
            (out / filename(best, L, seed)).write_text(U.dumps(x["T"]))
            counts = [[[len(ln) for ln in para] for para in pg] for pg in x["T"]]
            (out / filename(best, L, seed).replace(".lines.jsonl", ".counts.json")).write_text(json.dumps(counts) + "\n")
    favored = (all(res[L]["wordmi_ok"] and res[L]["near_ok"] and res[L]["edge_ok"] for L in "AB")
               and res["A"]["misses"] <= 2 and res["B"]["misses"] <= 4)
    verdict = "refuted" if not both else "favored" if favored else "undecided"

    emit("", f"{'Chosen on A' if both else 'No k with word-pair MI and edge excess within 25%; closest word-pair MI on A (outside the rule)'}: "
         f"k = {best}. Legality, B runs: pass.", "", "### Chosen setting, medians of seeds 455-459", "",
         f"| Layout | Misses per seed | Median | {COLS} |", f"|---|---|---:|{RULE}")
    for L in "AB":
        emit(f"| {L}{' (held out)' if L == 'B' else ''} | {' '.join(map(str, res[L]['seeds']))} | {res[L]['misses']} | {cells(res[L], L)} |")

    emit("", "### Gates, medians of seeds 455-459 (pass marks of T461)", "", f"| Text | {N.HEAD} |", "|---|" + "---:|" * 5)
    for L in "AB":
        emit(f"| Voynich {L} | {N.row(VG[L])} |", f"| Walk {L} | {N.row(res[L]['gate'], VG[L])} |")

    for L in "AB":
        emit("", f"### T448 traits, layout {L}, medians of seeds 455-459", "",
             f"| Trait | Voynich {L} | Walk | Seeds matching |", "|---|---:|---:|---:|")
        for k in T4.KEYS:
            xs = [x["r"][k] for x in runs[L]]
            v = tuple(med(a[i] for a in xs) for i in (0, 1)) if k == "drift" else med(xs)
            emit(f"| {SC.LABEL[k]} | {T4.fmt(k, W.TV[L][k])} | {T4.fmt(k, v)} | {5 - res[L]['missed'][k]}/5 |")

    emit("", f"Verdict: {verdict}")
    write()
    json.dump(dict(voynich=TARGET, voynich_edge=E, voynich_gates=VG, chart={show(e): show(c) for e, c in NAMED.items()}, grid={stem(k): dict(k=k, **v) for k, v in A.items()},
                   chosen=best, results=res, verdict=verdict), open(out / "t510.json", "w"), indent=1)
