"""T502: T500's one chart limited to prefix heads on both sheets (exploratory). Plan: results/t502/plan.md.
Usage: t502_shared_heads.py REPO BIBLES WORK DL OUTDIR [spread]"""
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
import t500_walk_bj as T5  # noqa: E402

SEEDS, S, MOVE, J_A, JS = TW.SEEDS, T5.S, T5.MOVE, T5.J_A, T5.JS
SPREAD_CHARTS, SPREAD_J = ("r1", "r2", "r3", "r5"), (.30, .35, .40)
V, TAB = W.V, W.TAB


def head_of(p): return p[0] if p else ""


def rows_on(L, h): return [r for r, p in enumerate(TAB[L][0]) if head_of(p) == h]


def shared_heads(): return sorted({head_of(p) for p in TAB["A"][0]} & {head_of(p) for p in TAB["B"][0]})


def draw(name, g, pool_heads): return random.Random(f"t486-{U.CHART_SEEDS[name]}-{g}").choice(pool_heads)


def full_chart(name):
    """T500's route: the head list is A's; B takes every row with the head, or none."""
    rows_a, shown = U.unfitted(TAB["A"], name)
    heads = {g: ("" if h == "empty" else h) for g, (h, _) in shown.items()}
    return heads, {"A": rows_a, "B": {g: r for g, h in heads.items() if (r := rows_on("B", h))}}


def shared_chart(name):
    """Same draw over the heads both sheets have; ending glyphs of both sheets."""
    ends = set(U.unfitted(TAB["A"], name)[1]) | set(U.unfitted(TAB["B"], name)[1])
    pool_heads = shared_heads()
    heads = {g: draw(name, g, pool_heads) for g in sorted(ends)}
    return heads, {L: {g: rows_on(L, h) for g, h in heads.items()} for L in "AB"}


def install(rows): W.LINK["A"] = rows["A"], None; W.LINK["B"] = rows["B"], None


def run(job):
    """job: (chart kind, chart name, section, j, seed)."""
    kind, name, L, j, seed = job
    install((full_chart if kind == "full" else shared_chart)(name)[1])
    x = W.run((L, S, MOVE, j, False, seed)); x["gate"] = N.gate(x["T"])
    return x


def layout(T): return [[[len(ln) for ln in para] for para in page] for page in T]


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]).resolve(); out.mkdir(parents=True, exist_ok=True)
    spread = len(sys.argv) > 6 and sys.argv[6] == "spread"
    for L in "AB":
        V[L] = SC.structure(L); W.TV[L] = T4.measures(V[L], T4.SEED); TAB[L] = TW.table(SC.words(V[L]))
    E = {L: G.edge_excess(TW.flat(V[L])) for L in "AB"}
    VG = {L: N.gate(V[L]) for L in "AB"}
    pool = multiprocessing.get_context("fork").Pool(4)
    md = ["## T502: one chart limited to heads on both sheets (exploratory)", ""]

    def emit(*lines):
        md.extend(lines); print("\n".join(lines), flush=True)

    def write(name):
        (out / name).write_text("\n".join(md) + "\n")

    def five(kind, chart, L, j):
        runs = pool.map(run, [(kind, chart, L, j, seed) for seed in SEEDS], chunksize=1)
        print(kind, chart, L, j, [len(x["miss"]) for x in runs], [round(x["edge"], 3) for x in runs], file=sys.stderr, flush=True)
        return runs

    def med(runs, k): return statistics.median(x["gate"][k] for x in runs)
    def misses(runs): return statistics.median(len(x["miss"]) for x in runs)
    def off(e, L): return (e - E[L]) / E[L]
    def missed(runs): return {k: sum(k in x["miss"] for x in runs) for k in T4.KEYS if any(k in x["miss"] for x in runs)}

    if spread:
        emit("", "### Spread over chart draws (exploratory), B, medians of seeds 455-459", "",
             f"Voynich B edge excess {E['B']:+.3f}.", "",
             "| Chart | Heads | j_B | Misses per seed | Median | Edge excess | Off Voynich B | Chartless B glyphs |", "|---|---|---:|---|---:|---:|---:|---:|")
        data = {}
        for name in ("r4", *SPREAD_CHARTS):
            for kind in ("full", "shared"):
                heads, rows = (full_chart if kind == "full" else shared_chart)(name)
                none = sorted(set(U.unfitted(TAB["B"], name)[1]) - set(rows["B"]))
                for j in SPREAD_J:
                    r = five(kind, name, "B", j); e = statistics.median(x["edge"] for x in r)
                    data[f"{name}_{kind}_{j:.2f}"] = dict(seeds=[len(x["miss"]) for x in r], median=misses(r), edge=e, none=none, missed=missed(r))
                    emit(f"| {name} | {kind} | {j:.2f} | {' '.join(str(len(x['miss'])) for x in r)} | {misses(r)} | {e:+.3f} | {off(e, 'B'):+.1%} | {len(none)} |")
        write("spread.md"); json.dump(data, open(out / "spread.json", "w"), indent=1); sys.exit()

    emit("", "### Controls", "")
    install(full_chart("r4")[1]); 
    heads_full, rows_full = full_chart("r4")
    ref5, ref4 = out.parent / "t500", out.parent / "t486"
    resA = five("full", "r4", "A", J_A)
    sameA = sum(U.dumps(x["T"]).encode() == (ref4 / U.filename("r4", J_A, S, MOVE, "A", seed)).read_bytes() for seed, x in zip(SEEDS, resA))
    resB = five("full", "r4", "B", .35)
    sameB = sum(U.dumps(x["T"]).encode() == (ref5 / U.filename("r4", .35, S, MOVE, "B", seed)).read_bytes() for seed, x in zip(SEEDS, resB))
    c1 = sameA == sameB == len(SEEDS)
    emit(f"1. Full-heads chart (T500's): A j .15 byte-identical to T486's {sameA}/5; B j .35 byte-identical to T500's {sameB}/5: {'pass' if c1 else 'FAIL'}")
    heads_sh, rows_sh = shared_chart("r4")
    endsA, endsB = set(U.unfitted(TAB["A"], "r4")[1]), set(U.unfitted(TAB["B"], "r4")[1])
    c2 = all(rows_sh["A"][g] for g in endsA) and all(rows_sh["B"][g] for g in endsA | endsB) and endsB <= set(rows_sh["B"])
    emit(f"2. Coverage: every ending glyph of either sheet has rows on both sheets under the shared chart: {'pass' if c2 else 'FAIL'}")
    grid = {j: five("shared", "r4", "B", j) for j in JS} if c1 and c2 else {}
    shA = five("shared", "r4", "A", J_A) if c1 and c2 else []
    runs_all = resA + resB + [x for r in grid.values() for x in r] + shA
    c3 = all(x["legal"] for x in runs_all)
    emit(f"3. Legality, {len(runs_all)} runs: {'pass' if c3 else 'FAIL'}")
    if not (c1 and c2 and c3):
        emit("", "Verdict: control-failed"); write("t502.md"); sys.exit()

    emit("", "### The chart: ending glyph -> head, rows on A / B", "", "| Glyph | T500 head | Rows A / B | Shared head | Rows A / B |", "|---|---|---:|---:|---:|---:|"[:0] or "|---|---|---:|---|---:|")
    shown = lambda h: h or "empty"
    for g in sorted(heads_sh):
        old = heads_full.get(g)
        emit(f"| {g} | {shown(old) if old is not None else '-'} | {len(rows_full['A'].get(g, []))} / {len(rows_full['B'].get(g, []))} | "
             f"{shown(heads_sh[g])}{' (changed)' if old != heads_sh[g] else ''} | {len(rows_sh['A'][g])} / {len(rows_sh['B'][g])} |")
    emit("", f"Shared heads: {', '.join(shown(h) for h in shared_heads())}. Heads on A only: "
         f"{', '.join(shown(h) for h in sorted({head_of(p) for p in TAB['A'][0]} - set(shared_heads()))) or 'none'}. "
         f"Heads on B only: {', '.join(shown(h) for h in sorted({head_of(p) for p in TAB['B'][0]} - set(shared_heads()))) or 'none'}.")

    curve = {j: dict(seeds=[len(x["miss"]) for x in r], misses=misses(r), edges=[x["edge"] for x in r],
                     edge=statistics.median(x["edge"] for x in r), gate={k: med(r, k) for k in r[0]["gate"]},
                     passes=N.passes({k: med(r, k) for k in r[0]["gate"]}, VG["B"]), missed=missed(r)) for j, r in grid.items()}
    j = min(JS, key=lambda v: (abs(curve[v]["edge"] - E["B"]), v))
    within = abs(off(curve[j]["edge"], "B")) <= .25; m = curve[j]["misses"]
    t500 = json.load(open(ref5 / "t500.json"))
    name = U.stem("r4s", j, S, MOVE)
    for L, jj, rr in (("A", J_A, shA), ("B", j, grid[j])):
        for seed, x in zip(SEEDS, rr):
            fn = f"{name}_{L}" + ("" if seed == SEEDS[0] else f"_seed{seed}")
            (out / f"{fn}.lines.jsonl").write_text(U.dumps(x["T"]))
            (out / f"{fn}.layout.json").write_text(json.dumps(layout(x["T"]), separators=(",", ":")) + "\n")

    emit("", "### B: j grid, medians of seeds 455-459 (shared-head chart)", "", f"Voynich B edge excess {E['B']:+.3f}.", "",
         "| j_B | Misses per seed | Median | T500 median | Edge excess | Off Voynich B | Gates pass |", "|---:|---|---:|---:|---:|---:|---|")
    for v, c in curve.items():
        t5 = t500["curve"][f"{v:.2f}"]
        emit(f"| {v:.2f}{' (fit)' if v == j else ''} | {' '.join(map(str, c['seeds']))} | {c['misses']} | {t5['misses']} | {c['edge']:+.3f} | "
             f"{off(c['edge'], 'B'):+.1%} | {' '.join(k + ('✓' if v else '✗') for k, v in c['passes'].items())} |")
    emit("", "Times each trait is missed on B (of 5), at T502's fitted j_B, and T500 at the same j and at its own fitted j_B .35:", "",
         f"| Trait | T502 j {j:.2f} | T500 j {j:.2f} | T500 j 0.35 |", "|---|---:|---:|---:|")
    t5m, t5f = t500["curve"][f"{j:.2f}"]["missed"], t500["curve"]["0.35"]["missed"]
    for k in T4.KEYS:
        emit(f"| {SC.LABEL[k]} | {curve[j]['missed'].get(k, 0)} | {t5m.get(k, 0)} | {t5f.get(k, 0)} |")

    emit("", "### Gates, B, medians of seeds 455-459 (pass marks of T461)", "", f"| Text | {N.HEAD} |", "|---|" + "---:|" * 5)
    emit(f"| Voynich B | {N.row(VG['B'])} |", f"| T502 walk B, j {j:.2f} | {N.row(curve[j]['gate'], VG['B'])} |",
         f"| T500 walk B, j 0.35 | {N.row(t500['chosen']['B']['gate'], VG['B'])} |")
    gA = {k: med(shA, k) for k in shA[0]["gate"]}
    emit("", "### A at j .15 under the shared chart (descriptive)", "", "| Text | " + N.HEAD + " |", "|---|" + "---:|" * 5,
         f"| Voynich A | {N.row(VG['A'])} |", f"| T502 walk A | {N.row(gA, VG['A'])} |",
         "", f"A misses per seed: {' '.join(str(len(x['miss'])) for x in shA)} (T500: 2 2 2 2 2). "
         f"A edge excess {statistics.median(x['edge'] for x in shA):+.3f} (Voynich {E['A']:+.3f}).")

    emit("", f"### T448 traits, layout B, j {j:.2f}", "", "| Trait | Voynich B | Walk | Seeds matching |", "|---|---:|---:|---:|")
    for k in T4.KEYS:
        xs = [x["r"][k] for x in grid[j]]
        v = tuple(statistics.median(a[i] for a in xs) for i in (0, 1)) if k == "drift" else statistics.median(xs)
        emit(f"| {SC.LABEL[k]} | {T4.fmt(k, W.TV['B'][k])} | {T4.fmt(k, v)} | {sum(k not in x['miss'] for x in grid[j])}/5 |")

    emit("", f"j_A / j_B = {J_A:.2f} / {j:.2f} = {J_A / j:.2f}.", "",
         f"Edge excess within 25% at the fitted j_B: {within}. Misses at the fitted j_B: {m} (T500: {t500['chosen']['B']['misses']}).",
         "", "Verdict: exploratory (no verdict by the plan)")
    write("t502.md")
    json.dump(dict(voynich_edge=E, voynich_gates=VG, heads_shared=heads_sh, heads_full=heads_full, chosen_j=j,
                   curve={f"{v:.2f}": c for v, c in curve.items()}, A=dict(seeds=[len(x["miss"]) for x in shA], gate=gA)),
              open(out / "t502.json", "w"), indent=1)
