"""T501: T500's sheet walk under other finger rules. Plan and rules: results/t501/plan.md.
Usage: t501_finger.py REPO BIBLES WORK DL OUTDIR"""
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

SEEDS, CHART, MOVE = TW.SEEDS, "r4", "jump"
J = {"A": .15, "B": .35}
T500 = ("indep", .2)
GRID = [T500, ("indep", .1), ("indep", .05), ("indep", 0), ("skip", .2), ("skip", .1)]
FINGER = ["indep"]


def compose(tab, n, s, move, seed, j=0, link=None, skel=None, scale=None, one=False):
    """W.compose with jumps only; under "skip" a finger that would stay slips down one row."""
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
        for i in range(len(tab)):
            if rnd.random() < s:
                if FINGER[0] == "skip": row[i] = (row[i] + 1) % TW.ROWS
                continue
            row[i] = rnd.randrange(TW.ROWS)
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


W.compose = compose


def run(job):
    """job: (section, rule, s, seed)."""
    L, rule, s, seed = job
    FINGER[0] = rule
    x = W.run((L, s, MOVE, J[L], False, seed))
    x["gate"] = N.gate(x["T"])
    return x


def stem(rule, s):
    return f"{rule}_s{int(round(s * 100)):02d}"


def filename(rule, s, L, seed):
    return f"{stem(rule, s)}_{L}" + ("" if seed == SEEDS[0] else f"_seed{seed}") + ".lines.jsonl"


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]).resolve(); out.mkdir(parents=True, exist_ok=True)
    for L in "AB":
        W.V[L] = SC.structure(L); W.TV[L] = T4.measures(W.V[L], T4.SEED); W.TAB[L] = TW.table(SC.words(W.V[L]))
    rows_a, shown = U.unfitted(W.TAB["A"], CHART)
    on_b = {g: [r for r, p in enumerate(W.TAB["B"][0]) if (p[0] if p else "empty") == h] for g, (h, _) in shown.items()}
    W.LINK["A"] = rows_a, shown
    W.LINK["B"] = {g: r for g, r in on_b.items() if r}, None
    E = {L: G.edge_excess(TW.flat(W.V[L])) for L in "AB"}
    NEAR = {L: W.TV[L]["near"] for L in "AB"}
    VG = {L: N.gate(W.V[L]) for L in "AB"}
    pool = multiprocessing.get_context("fork").Pool(2)
    md = ["## T501: a finger that does not linger on one row", ""]

    def emit(*lines):
        md.extend(lines); print("\n".join(lines), flush=True)

    def write():
        (out / "t501.md").write_text("\n".join(md) + "\n")

    def five(L, rule, s):
        runs = pool.map(run, [(L, rule, s, seed) for seed in SEEDS], chunksize=1)
        print(L, rule, s, [len(x["miss"]) for x in runs], [round(x["r"]["near"], 3) for x in runs],
              [round(x["edge"], 3) for x in runs], file=sys.stderr, flush=True)
        return runs

    def med(xs):
        return statistics.median(xs)

    def off(x, v):
        return (x - v) / v

    def stats(runs, L):
        near, edge = med(x["r"]["near"] for x in runs), med(x["edge"] for x in runs)
        return dict(seeds=[len(x["miss"]) for x in runs], misses=med(len(x["miss"]) for x in runs),
                    near=near, nears=[x["r"]["near"] for x in runs], near_ok=abs(off(near, NEAR[L])) <= .25,
                    edge=edge, edges=[x["edge"] for x in runs], edge_ok=abs(off(edge, E[L])) <= .25,
                    gate={k: med(x["gate"][k] for x in runs) for k in runs[0]["gate"]},
                    missed={k: sum(k in x["miss"] for x in runs) for k in T4.KEYS},
                    traits=[x["r"] for x in runs])

    print(md[0])
    emit("", "### Controls", "")
    ref = out.parent / "t500"
    base = {L: five(L, *T500) for L in "AB"}
    c1 = True
    for L in "AB":
        same = sum(U.dumps(x["T"]).encode() == (ref / U.filename(CHART, J[L], T500[1], MOVE, L, seed)).read_bytes()
                   for seed, x in zip(SEEDS, base[L]))
        c1 &= same == len(SEEDS)
        emit(f"1{L}. indep s .2, layout {L}, j {J[L]}: {same} of {len(SEEDS)} texts byte-identical to T500's: "
             f"{'pass' if same == len(SEEDS) else 'FAIL'}")
    grid = {k: base["A"] if k == T500 else five("A", *k) for k in GRID} if c1 else {}
    runs_all = base["A"] + base["B"] + [x for k, r in grid.items() if k != T500 for x in r]
    c2 = all(x["legal"] for x in runs_all)
    emit(f"2. Legality, {len(runs_all)} control and grid runs: {'pass' if c2 else 'FAIL'}")
    if not (c1 and c2):
        emit("", "Verdict: control-failed"); write(); sys.exit()

    A = {k: stats(r, "A") for k, r in grid.items()}
    emit("", "### Grid on A, medians of seeds 455-459", "",
         f"Voynich A: near-repeat excess {NEAR['A']:+.1%}, edge excess {E['A']:+.3f}.", "",
         "| Rule | s | Misses per seed | Median | Near-repeat excess | Off Voynich | Edge excess | Off Voynich |",
         "|---|---:|---|---:|---:|---:|---:|---:|")
    for (rule, s), a in A.items():
        emit(f"| {rule} | {s} | {' '.join(map(str, a['seeds']))} | {a['misses']} | {a['near']:+.1%}{' ✓' if a['near_ok'] else ' ✗'} | "
             f"{off(a['near'], NEAR['A']):+.1%} | {a['edge']:+.3f}{' ✓' if a['edge_ok'] else ' ✗'} | {off(a['edge'], E['A']):+.1%} |")

    both = [k for k in GRID if A[k]["near_ok"] and A[k]["edge_ok"]]
    closest = lambda k: abs(off(A[k]["near"], NEAR["A"]))
    best = min(both, key=lambda k: (A[k]["misses"], closest(k))) if both else min(GRID, key=lambda k: (closest(k), A[k]["misses"]))
    runs = {"A": grid[best], "B": base["B"] if best == T500 else five("B", *best)}
    res = {L: stats(runs[L], L) for L in "AB"}
    legal = all(x["legal"] for x in runs["B"])
    for L in "AB":
        for seed, x in zip(SEEDS, runs[L]):
            (out / filename(*best, L, seed)).write_text(U.dumps(x["T"]))
    favored = (all(res[L]["near_ok"] for L in "AB") and res["A"]["misses"] <= 2 and res["B"]["misses"] <= 5)
    verdict = "control-failed" if not legal else "refuted" if not both else "favored" if favored else "undecided"

    emit("", f"{'Chosen on A' if both else 'No setting within 25% on both; closest near-repeats on A (outside the rule)'}: "
         f"{best[0]}, s = {best[1]}. Legality, B runs: {'pass' if legal else 'FAIL'}.", "",
         "### Chosen setting, medians of seeds 455-459", "",
         "| Layout | j | Misses per seed | Median | Near-repeat excess | Off Voynich | Edge excess | Off Voynich |",
         "|---|---:|---|---:|---:|---:|---:|---:|")
    for L in "AB":
        r = res[L]
        emit(f"| {L}{' (held out)' if L == 'B' else ''} | {J[L]} | {' '.join(map(str, r['seeds']))} | {r['misses']} | "
             f"{r['near']:+.1%} | {off(r['near'], NEAR[L]):+.1%} | {r['edge']:+.3f} | {off(r['edge'], E[L]):+.1%} |")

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
    json.dump(dict(voynich_edge=E, voynich_near=NEAR, voynich_gates=VG, grid={stem(*k): v for k, v in A.items()},
                   chosen=dict(rule=best[0], s=best[1]), results=res, verdict=verdict), open(out / "t501.json", "w"), indent=1)
