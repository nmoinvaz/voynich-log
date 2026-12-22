"""T500: one unfitted junction chart for Currier A and B, with B's own j. Plan: results/t500/plan.md.
Usage: t500_walk_bj.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, statistics, sys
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

SEEDS, CHART, S, MOVE, J_A = TW.SEEDS, "r4", .2, "jump", .15
JS = [round(.15 + .05 * i, 2) for i in range(10)]


def run(job):
    """job: (section, j, seed)."""
    L, j, seed = job
    x = W.run((L, S, MOVE, j, False, seed))
    x["gate"] = N.gate(x["T"])
    return x


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]).resolve(); out.mkdir(parents=True, exist_ok=True)
    for L in "AB":
        W.V[L] = SC.structure(L); W.TV[L] = T4.measures(W.V[L], T4.SEED); W.TAB[L] = TW.table(SC.words(W.V[L]))
    rows_a, shown = U.unfitted(W.TAB["A"], CHART)
    heads = {g: h for g, (h, _) in shown.items()}
    on_b = {g: [r for r, p in enumerate(W.TAB["B"][0]) if (p[0] if p else "empty") == h] for g, h in heads.items()}
    W.LINK["A"] = rows_a, shown
    W.LINK["B"] = {g: r for g, r in on_b.items() if r}, None
    b_own = U.unfitted(W.TAB["B"], CHART)[1]
    E = {L: G.edge_excess(TW.flat(W.V[L])) for L in "AB"}
    VG = {L: N.gate(W.V[L]) for L in "AB"}
    pool = multiprocessing.get_context("fork").Pool(2)
    md = ["## T500: one unfitted chart for both sections, with B's own j", ""]

    def emit(*lines):
        md.extend(lines); print("\n".join(lines), flush=True)

    def write():
        (out / "t500.md").write_text("\n".join(md) + "\n")

    def five(L, j):
        runs = pool.map(run, [(L, j, seed) for seed in SEEDS], chunksize=1)
        print(L, j, [len(x["miss"]) for x in runs], [round(x["edge"], 3) for x in runs], file=sys.stderr, flush=True)
        return runs

    print(md[0])
    emit("", "### The chart (ending glyph -> prefix head; rows of 200 on each sheet)", "",
         "| Glyph | Head | Rows on A | Rows on B |", "|---|---|---:|---:|")
    for g, h in sorted(heads.items()):
        emit(f"| {g} | {h} | {len(rows_a[g])} | {len(on_b[g])} |")
    emit("", "Heads with no row on B's sheet: " + (", ".join(sorted({heads[g] for g, r in on_b.items() if not r})) or "none") + ".",
         "B ending glyphs the chart does not list: " + (", ".join(sorted(set(b_own) - set(heads))) or "none") + ".")

    emit("", "### Controls", "")
    res = {"A": five("A", J_A)}
    ref = out.parent / "t486"
    same = sum(U.dumps(x["T"]).encode() == (ref / U.filename(CHART, J_A, S, MOVE, "A", seed)).read_bytes()
               for seed, x in zip(SEEDS, res["A"]))
    c1 = same == len(SEEDS)
    emit(f"1. A at {CHART}, j {J_A}, s {S}, {MOVE}: {same} of {len(SEEDS)} texts byte-identical to T486's: {'pass' if c1 else 'FAIL'}")
    grid = {j: five("B", j) for j in JS} if c1 else {}
    runs_all = res["A"] + [x for r in grid.values() for x in r]
    c2 = all(x["legal"] for x in runs_all)
    emit(f"2. Legality, {len(runs_all)} runs: {'pass' if c2 else 'FAIL'}")
    if not (c1 and c2):
        emit("", "Verdict: control-failed"); write(); sys.exit()

    def med(runs, k):
        return statistics.median(x["gate"][k] for x in runs)

    def misses(runs):
        return statistics.median(len(x["miss"]) for x in runs)

    def off(e, L):
        return (e - E[L]) / E[L]

    curve = {j: dict(seeds=[len(x["miss"]) for x in r], misses=misses(r), edges=[x["edge"] for x in r],
                     edge=statistics.median(x["edge"] for x in r),
                     gate={k: med(r, k) for k in r[0]["gate"]},
                     missed={k: sum(k in x["miss"] for x in r) for k in T4.KEYS}) for j, r in grid.items()}
    j = min(JS, key=lambda v: (abs(curve[v]["edge"] - E["B"]), v))
    res["B"] = grid[j]
    for L, jj in (("A", J_A), ("B", j)):
        for seed, x in zip(SEEDS, res[L]):
            (out / U.filename(CHART, jj, S, MOVE, L, seed)).write_text(U.dumps(x["T"]))

    within = abs(off(curve[j]["edge"], "B")) <= .25
    m = curve[j]["misses"]
    verdict = "favored" if within and m <= 4 else "refuted" if within and m >= 7 else "undecided"

    emit("", "### B: j grid, medians of seeds 455-459", "", f"Voynich B edge excess {E['B']:+.3f}.", "",
         "| j_B | Misses per seed | Median | Edge excess | Off Voynich B |", "|---:|---|---:|---:|---:|")
    for v, c in curve.items():
        emit(f"| {v:.2f}{' (fit)' if v == j else ''} | {' '.join(map(str, c['seeds']))} | {c['misses']} | {c['edge']:+.3f} | {off(c['edge'], 'B'):+.1%} |")

    emit("", "### Chosen settings", "", "| Layout | j | Misses per seed | Median | Edge excess | Off Voynich |", "|---|---:|---|---:|---:|---:|")
    summary = {}
    for L, jj in (("A", J_A), ("B", j)):
        r = res[L]; e = statistics.median(x["edge"] for x in r)
        summary[L] = dict(j=jj, seeds=[len(x["miss"]) for x in r], misses=misses(r), edge=e, edges=[x["edge"] for x in r],
                          gate={k: med(r, k) for k in r[0]["gate"]}, passes=N.passes({k: med(r, k) for k in r[0]["gate"]}, VG[L]),
                          traits=[x["r"] for x in r], missed=[x["miss"] for x in r])
        emit(f"| {L} | {jj:.2f} | {' '.join(map(str, summary[L]['seeds']))} | {summary[L]['misses']} | {e:+.3f} | {off(e, L):+.1%} |")

    emit("", "### Gates, medians of seeds 455-459 (pass marks of T461)", "", f"| Text | {N.HEAD} |", "|---|" + "---:|" * 5)
    for L in "AB":
        emit(f"| Voynich {L} | {N.row(VG[L])} |", f"| Walk {L}, j {summary[L]['j']:.2f} | {N.row(summary[L]['gate'], VG[L])} |")

    for L in "AB":
        emit("", f"### T448 traits, layout {L}, medians of seeds 455-459", "",
             f"| Trait | Voynich {L} | Walk | Seeds matching |", "|---|---:|---:|---:|")
        for k in T4.KEYS:
            xs = [x["r"][k] for x in res[L]]
            v = tuple(statistics.median(a[i] for a in xs) for i in (0, 1)) if k == "drift" else statistics.median(xs)
            emit(f"| {SC.LABEL[k]} | {T4.fmt(k, W.TV[L][k])} | {T4.fmt(k, v)} | {sum(k not in x['miss'] for x in res[L])}/5 |")

    emit("", f"j_A / j_B = {J_A:.2f} / {j:.2f} = {J_A / j:.2f}. T484's q ratio: .50 / .70 = {.5 / .7:.2f}.", "", f"Verdict: {verdict}")
    write()
    json.dump(dict(voynich_edge=E, voynich_gates=VG, heads=heads, curve={f"{v:.2f}": c for v, c in curve.items()},
                   chosen=summary, verdict=verdict), open(out / "t500.json", "w"), indent=1)
