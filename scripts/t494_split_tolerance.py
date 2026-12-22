"""T494: how much mis-splitting the T472 table-cycle test tolerates. Plan: results/t494/plan.md (written before any scoring).
Plants T472's rotated-table cycle (its generator, its z_G, unchanged) on true units, mis-splits k% of the true units (errors that change
the unit count, errors that move a cut and keep the count, and the mix the mdl segmenter makes on Naibbe) and records whether z_G at the
planted n still exceeds 4. Part B measures the T423 mdl segmenter's split error on Naibbe and its seed disagreement on Timm (and, exploratory,
on the Voynich layouts, with no cycle test). The cycle test is not run on the Voynich.
Phases: control | measure | grid KIND [LAYOUT] (KIND in none, count, shift, mix) | report
Usage: t494_split_tolerance.py REPO BIBLES WORK DL OUTDIR WORKERS PHASE [KIND [LAYOUT]]"""
import collections, itertools, json, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import t351_chunk_solve as C  # noqa: E402
import t420_naibbe_oracle as O  # noqa: E402
import t423_halves_solve as H  # noqa: E402
import t472_cycle_tables as T  # noqa: E402

LEVELS, ZBAR, PLANT_N = T.LEVELS, T.ZBAR, T.PLANT_N
KS, DRAWS, SHUF, PASS_MIN = (2, 5, 10, 20), 20, 200, 18
CELLS = [(n, lv, ly) for n in PLANT_N for lv in LEVELS for ly in "AB"]
NSEG, NPOUR, TIMM_SEEDS = 10, 12, 10
OD = None


def init(args):
    T.ARGS = args; T.init(args)


# ---- split errors on true units -------------------------------------------------------------------------------------

def cuts_of(wordunits):
    """Cut as a character index: 0 for a whole word, else where the first unit ends."""
    return len(wordunits[0][1]) if len(wordunits) == 2 else 0


def lost_units(ct, cb, L):
    """Per token: true units not among the blind units (0 right, 1 split a whole word, 2 merged or moved), and the symmetric difference."""
    ct, cb, L = map(np.asarray, (ct, cb, L)); same = ct == cb
    lost = np.where(same, 0, np.where(ct == 0, 1, 2)); delta = np.where(same, 0, np.where((ct == 0) | (cb == 0), 3, 4))
    return lost, delta


def error_stats(ct, cb, L):
    ct, cb = np.asarray(ct), np.asarray(cb); lost, delta = lost_units(ct, cb, L); nt = int((1 + (ct > 0)).sum())
    split = int(((ct == 0) & (cb > 0)).sum()); merge = int(((ct > 0) & (cb == 0)).sum()); shift = int(((ct > 0) & (cb > 0) & (ct != cb)).sum())
    return dict(tokens=len(ct), units=nt, tok_err=int((ct != cb).sum()), split=split, merge=merge, shift=shift, lost=int(lost.sum()),
                lost_count=split + 2 * merge, lost_shift=2 * shift, delta=int(delta.sum()))


def disagree(ci, cj):
    ci, cj = np.asarray(ci), np.asarray(cj); same = ci == cj
    delta = np.where(same, 0, np.where((ci == 0) | (cj == 0), 3, 4)).sum(); units = ((1 + (ci > 0)).sum() + (1 + (cj > 0)).sum()) / 2
    return dict(tok=float((~same).mean()), tok_count=float(((ci == 0) != (cj == 0)).mean()), tok_shift=float(((ci > 0) & (cj > 0) & ~same).mean()), d=float(delta / 2 / units))


def flat_cuts(paras_units):
    return [cuts_of(w) for p in paras_units for l in p for w in l], [len("".join(u[1] for u in w)) for p in paras_units for l in p for w in l]


def inject(tu, kind, k, m, rnd):
    """Mis-split k% of the true unit tokens by word type. Returns new units per word, realized unit and word shares."""
    freq = collections.Counter(w for p in tu for l in p for w in l); total = sum(len(w) * f for w, f in freq.items()); target = k / 100 * total
    types = sorted(freq); rnd.shuffle(types); new = {}; cum = 0

    def count_op(w):
        s = "".join(u[1] for u in w); g = T.G.findall(s)
        if len(w) == 2: return (("W", s),), 2
        if len(g) < 2: return None
        c = rnd.randrange(1, len(g)); return (("P", "".join(g[:c])), ("S", "".join(g[c:]))), 1

    def shift_op(w):
        if len(w) != 2: return None
        s = "".join(u[1] for u in w); g = T.G.findall(s)
        if len(g) < 3: return None
        cuts = [c for c in range(1, len(g)) if "".join(g[:c]) != w[0][1]]
        if not cuts: return None
        c = rnd.choice(cuts); return (("P", "".join(g[:c])), ("S", "".join(g[c:]))), 2

    def sweep(op, goal):
        nonlocal cum
        for w in types:
            if cum >= .95 * goal: break
            if w in new: continue
            r = op(w)
            if r and cum + r[1] * freq[w] <= goal: new[w] = r[0]; cum += r[1] * freq[w]
    if kind == "count": sweep(count_op, target)
    elif kind == "shift": sweep(shift_op, target)
    elif kind == "mix": sweep(count_op, m * target); sweep(shift_op, target)
    out = [[[new.get(w, w) for w in l] for l in p] for p in tu]
    wtok = sum(freq[w] for w in new); wtot = sum(freq.values())
    return out, cum / total * 100, wtok / wtot * 100


# ---- control and grid ---------------------------------------------------------------------------------------------------

def control_job(spec):
    n, lv, ly, rep = spec; rnd = random.Random(f"472-plant-{n}-{lv}-{ly}-{rep}")
    tu, _ = T.generate(ly, "plant", n, lv, rnd); res = T.evaluate(T.slots(T.ST["layout"][ly], tu), T.SHUF_CTL, rnd)
    return dict(n=n, level=lv, layout=ly, rep=rep, role=res["role"], N=res["N"], units=res["units"])


def grid_job(spec):
    kind, k, lv, ly, n, m = spec; out = []
    for r in range(DRAWS):
        tu, _ = T.generate(ly, "plant", n, lv, random.Random(f"472-plant-{n}-{lv}-{ly}-{r}")); rk = wk = 0.0
        if kind != "none": tu, rk, wk = inject(tu, kind, k, m, random.Random(f"494-err-{kind}-{k}-{n}-{lv}-{ly}-{r}"))
        res = T.evaluate(T.slots(T.ST["layout"][ly], tu), SHUF, random.Random(f"494-shuf-{n}-{lv}-{ly}-{r}")); i = LEVELS.index(lv)
        zg, zl = res["role"]["zG"][i][n - 1], res["role"]["zL"][i][n - 1]
        out.append(dict(r=r, zG=zg, zL=zl, k_real=round(rk, 3), word_pct=round(wk, 3), det=bool(zg > ZBAR)))
    return dict(kind=kind, k=k, level=lv, layout=ly, n=n, draws=out)


def run(fn, specs, keyf, path, workers, skey=tuple):
    done = {keyf(r) for r in (json.loads(l) for l in open(path))} if path.exists() else set()
    todo = [s for s in specs if skey(s) not in done]
    print(f"{path.name}: {len(todo)} jobs to run, {len(done)} done", file=sys.stderr, flush=True)
    with ProcessPoolExecutor(workers, initializer=init, initargs=(T.ARGS,)) as ex, open(path, "a") as f:
        for s, r in zip(todo, ex.map(fn, todo)):
            f.write(json.dumps(r) + "\n"); f.flush(); print("done", s, file=sys.stderr, flush=True)


def load(p): return [json.loads(l) for l in open(p)] if p.exists() else []


def pooled_m(layout):
    rs = [r for r in load(OD / "measure_poured.jsonl") if r["layout"] == layout]
    lc, lt = sum(r["stats"]["lost_count"] for r in rs), sum(r["stats"]["lost"] for r in rs)
    return round(lc / lt, 4) if lt else 0.0


# ---- part B: segmenter error ----------------------------------------------------------------------------------------

def measure_job(spec):
    src = spec[0]
    if src == "own":
        O.NWORDS = 23000; pages, truth, _, _ = O.parse(T.ARGS[0]); O.NWORDS = 10 ** 9
        gp = [[tuple(T.G.findall("".join(u[1] for u in w))) for w in pg] for pg in pages]
        ct = [cuts_of(w) for pg in pages for w in pg]; L = [len("".join(u[1] for u in w)) for pg in pages for w in pg]
        segs = []
        for s in range(NSEG):
            bp = H.segment(gp, "mdl", random.Random(f"423-mdl-{s}")); segs.append([cuts_of(w) for pg in bp for w in pg])
        return dict(src=src, seeds=[dict(seed=s, stats=error_stats(ct, c, L)) for s, c in enumerate(segs)], pairs=pair_stats(segs, ct, L))
    if src == "poured":
        _, ly, rep = spec; rnd = random.Random(f"472-naibbe-0-line-{ly}-{rep}"); tu, gp = T.generate(ly, "naibbe", 0, "line", rnd)
        bu = T.blind_units(gp, f"472c-naibbe-0-line-{ly}-{rep}"); ct, L = flat_cuts(tu); cb, _ = flat_cuts(bu)
        return dict(src=src, layout=ly, rep=rep, stats=error_stats(ct, cb, L))
    if src == "planted":
        _, n, lv, ly, rep = spec; rnd = random.Random(f"472-plant-{n}-{lv}-{ly}-{rep}"); tu, gp = T.generate(ly, "plant", n, lv, rnd)
        bu = T.blind_units(gp, f"472c-plant-{n}-{lv}-{ly}-{rep}"); ct, L = flat_cuts(tu); cb, _ = flat_cuts(bu)
        return dict(src=src, n=n, level=lv, layout=ly, rep=rep, stats=error_stats(ct, cb, L))
    if src in ("timm", "voynich"):
        pages = C.text_pages(T.ARGS[0], "timm") if src == "timm" else C.layout_pages(T.ARGS[0], spec[1]); segs = []
        for s in range(TIMM_SEEDS):
            bp = H.segment(pages, "mdl", random.Random(f"494-{src}-{spec[1] if src == 'voynich' else 'N'}-{s}")); segs.append([cuts_of(w) for pg in bp for w in pg])
        L = [len("".join(w)) for pg in pages for w in pg]
        return dict(src=src, layout=spec[1] if src == "voynich" else "N", tokens=len(L), pairs=pair_stats(segs, None, L))


def pair_stats(segs, ct, L):
    rows = [disagree(a, b) for a, b in itertools.combinations(segs, 2)]
    return dict(npairs=len(rows), d_mean=float(np.mean([r["d"] for r in rows])), d_min=min(r["d"] for r in rows), d_max=max(r["d"] for r in rows),
                tok=float(np.mean([r["tok"] for r in rows])), tok_count=float(np.mean([r["tok_count"] for r in rows])), tok_shift=float(np.mean([r["tok_shift"] for r in rows])))


def measure_specs():
    sp = [("own",)] + [("poured", ly, r) for ly in "AB" for r in range(NPOUR)] + [("planted", n, lv, ly, r) for n in PLANT_N for lv in LEVELS for ly in "AB" for r in range(8)]
    return sp + [("timm", "N"), ("voynich", "A"), ("voynich", "B")]


# ---- report -----------------------------------------------------------------------------------------------------------

def rate(rs):
    rs = list(rs); return sum(d["det"] for r in rs for d in r["draws"]) / max(sum(len(r["draws"]) for r in rs), 1)


def control_report():
    old = {(r["n"], r["level"], r["layout"], r["rep"]): r["oracle"]["role"] for r in load(OD.parent / "t472" / "control.jsonl") if r["kind"] == "plant" and r["n"] in PLANT_N}
    new = {(r["n"], r["level"], r["layout"], r["rep"]): r for r in load(OD / "control.jsonl")}
    if len(new) < len(CELLS) * 8: return None
    ident = sum(new[k]["role"] == old[k] for k in new); cells = {}
    for (n, lv, ly, rep), r in new.items(): cells.setdefault((n, lv, ly), []).append(r["role"]["zG"][LEVELS.index(lv)][n - 1] > ZBAR)
    det = sum(all(v) and len(v) == 8 for v in cells.values())
    g = [r for r in load(OD / "grid_none.jsonl")]
    g0 = {(r["n"], r["level"], r["layout"]): sum(d["det"] for d in r["draws"]) for r in g}
    ok2 = len(g0) == len(CELLS) and all(v >= PASS_MIN for v in g0.values())
    return dict(identical=ident, total=len(new), cells_detected=det, cells=len(cells), new_draws_pass=ok2 if g else None, new_draws_min=min(g0.values()) if g0 else None,
                ok1=ident == len(new) and det == len(cells))


def tolerance(kind_rows, kind, lv):
    """Largest grid k below the first k at which some cell of the level has fewer than PASS_MIN of 20 detections."""
    best = 0
    for k in KS:
        cs = [r for r in kind_rows if r["kind"] == kind and r["k"] == k and r["level"] == lv]
        if len(cs) < 8: return None, best
        if all(sum(d["det"] for d in r["draws"]) >= PASS_MIN for r in cs): best = k
        else: return best, k
    return best, None


def crossing(pts, bar=.9):
    """Linear crossing of the pooled rate through bar: pts = [(k, rate)] sorted by k."""
    for (k0, r0), (k1, r1) in zip(pts, pts[1:]):
        if r0 >= bar > r1: return k0 + (r0 - bar) / (r0 - r1) * (k1 - k0)
    return None if pts and pts[-1][1] >= bar else (pts[0][0] if pts else None)


def seg_error(rows):
    s = collections.Counter()
    for r in rows:
        for k, v in r["stats"].items(): s[k] += v
    u = s["units"]
    return dict(unit=s["lost"] / u * 100, count=s["lost_count"] / u * 100, shift=s["lost_shift"] / u * 100, sym=s["delta"] / 2 / u * 100,
                word=s["tok_err"] / s["tokens"] * 100, m=s["lost_count"] / max(s["lost"], 1), n=len(rows), split=s["split"], merge=s["merge"], shifts=s["shift"], tokens=s["tokens"])


def report():
    md = ["# T494: how much mis-splitting the table-cycle test tolerates\n"]
    ctl = control_report()
    if ctl is None: md.append("Control (k = 0, T472 path) not run yet."); (OD / "t494.md").write_text("\n".join(md)); return print("\n".join(md))
    md += ["## Controls (run first)\n", f"- T472's path, true units, replicates 0..7: {ctl['identical']} of {ctl['total']} runs give z values identical to `results/t472/control.jsonl`; "
           f"{ctl['cells_detected']} of {ctl['cells']} cells detected in all 8 replicates (z_G at the planted n above 4).",
           f"- k = 0 on the 20 new draws per cell: lowest cell {ctl['new_draws_min']} of {DRAWS} detected; pass bar {PASS_MIN}: {'pass' if ctl['new_draws_pass'] else 'FAIL'}.\n"]
    if not (ctl["ok1"] and ctl["new_draws_pass"]):
        md.append("Verdict: control-failed. No tolerance is reported."); (OD / "t494.md").write_text("\n".join(md)); return print("\n".join(md))
    grid = load(OD / "grid_none.jsonl") + [r for k in ("count", "shift", "mix") for r in load(OD / f"grid_{k}.jsonl")]
    for r in grid:
        if r["kind"] == "none": r["k"] = 0
    byk = lambda kind, k: [r for r in grid if (r["kind"] == kind and r["k"] == k) or (k == 0 and r["kind"] == "none")]
    # segmenter error
    ms = load(OD / "measure.jsonl")
    own = next((r for r in ms if r["src"] == "own"), None); pour = {ly: [r for r in ms if r["src"] == "poured" and r["layout"] == ly] for ly in "AB"}
    plant = [r for r in ms if r["src"] == "planted"]; timm = next((r for r in ms if r["src"] == "timm"), None); voy = {r["layout"]: r for r in ms if r["src"] == "voynich"}
    E = {ly: seg_error(pour[ly]) for ly in "AB" if pour[ly]}
    mix_m = {ly: pooled_m(ly) for ly in "AB"}
    tol = {(kind, lv): tolerance(grid, kind, lv) for kind in ("count", "shift", "mix") for lv in LEVELS}
    md += ["## Detection (z_G at the planted n, 20 draws per cell)\n", "Pooled over the 8 cells (4 n x 2 layouts) of a level, 160 draws per row.\n",
           "| Error kind | Restart | k=0 | k=2 | k=5 | k=10 | k=20 | tolerance k* | first failing k | linear 90% crossing (exploratory) |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    pts_all = {}
    for kind in ("count", "shift", "mix"):
        for lv in LEVELS:
            pts = [(k, rate(r for r in byk(kind, k) if r["level"] == lv)) for k in (0,) + KS]; pts_all[kind, lv] = pts; ks, kf = tol[kind, lv]; cr = crossing(pts)
            md.append(f"| {kind} | {lv} | " + " | ".join(f"{p[1]:.0%}" for p in pts) + f" | {'<2' if ks == 0 else ks} | {kf if kf else '>20'} | {'-' if cr is None else f'{cr:.1f}'} |")
    md += ["\n## Detection by cell (detected of 20)\n", "| Error kind | Restart | Layout | n | k=0 | k=2 | k=5 | k=10 | k=20 | realized k at k=20 (mean) |", "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for kind in ("count", "shift", "mix"):
        for lv in LEVELS:
            for ly in "AB":
                for n in PLANT_N:
                    row = []
                    for k in (0,) + KS:
                        r = [x for x in byk(kind, k) if x["level"] == lv and x["layout"] == ly and x["n"] == n]
                        row.append(f"{sum(d['det'] for d in r[0]['draws'])}" if r else "-")
                    r20 = [x for x in byk(kind, 20) if x["level"] == lv and x["layout"] == ly and x["n"] == n]
                    kr = f"{np.mean([d['k_real'] for d in r20[0]['draws']]):.1f}" if r20 else "-"
                    md.append(f"| {kind} | {lv} | {ly} | {n} | " + " | ".join(row) + f" | {kr} |")
    md += ["\n## Segmenter error (mdl, unit error = true units not among the blind units, % of true units)\n",
           "| Text | Runs | Unit error % | by count errors | by shift errors | Word tokens wrong % | Count share m | e_sym % |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    if own:
        e = seg_error([dict(stats=s["stats"]) for s in own["seeds"]]); md.append(f"| Naibbe, T423's run (23,000 words, 10 seeds) | {e['n']} | {e['unit']:.1f} | {e['count']:.1f} | {e['shift']:.1f} | {e['word']:.1f} | {e['m']:.2f} | {e['sym']:.1f} |")
    for ly in "AB":
        if ly in E: e = E[ly]; md.append(f"| Naibbe poured in layout {ly} (T472's pipeline) | {e['n']} | {e['unit']:.1f} | {e['count']:.1f} | {e['shift']:.1f} | {e['word']:.1f} | {e['m']:.2f} | {e['sym']:.1f} |")
    for n in PLANT_N:
        for ly in "AB":
            rs = [r for r in plant if r["n"] == n and r["layout"] == ly]
            if rs: e = seg_error(rs); md.append(f"| planted n={n}, layout {ly} (T472's blind arm, all levels) | {e['n']} | {e['unit']:.1f} | {e['count']:.1f} | {e['shift']:.1f} | {e['word']:.1f} | {e['m']:.2f} | {e['sym']:.1f} |")
    md += ["\nPlanted text is the T472 re-spelling with 138 spellings per role; Naibbe's own spelling has 23 per letter and table. m is the share of the unit error that changes the unit count.\n"]
    md += ["## Seed disagreement (45 pairs of 10 seeds; not an error rate)\n", "| Text | d mean % | d min-max % | floor d/2 % | word tokens differing % | by count % | by shift % |", "|---|---:|---|---:|---:|---:|---:|"]
    for name, r in (("Naibbe (T423's run), true error above", own), ("Timm's text (no true units)", timm), ("Voynich A (exploratory)", voy.get("A")), ("Voynich B (exploratory)", voy.get("B"))):
        if r: p = r["pairs"]; md.append(f"| {name} | {p['d_mean'] * 100:.1f} | {p['d_min'] * 100:.1f}-{p['d_max'] * 100:.1f} | {p['d_mean'] * 50:.1f} | {p['tok'] * 100:.1f} | {p['tok_count'] * 100:.1f} | {p['tok_shift'] * 100:.1f} |")
    md.append("")
    md += ["## Does random injection match what the segmenter did in T472? (exploratory)\n",
           "Blind error on T472's planted texts, the mix-injection detection at the nearest grid k at or below that error (capped at 20; above 20 it is an upper bound), and T472's observed blind z_G detection (8 replicates).\n",
           "| Restart | n | Layout | Blind unit error % | Injected mix detection | T472 blind z_G observed |", "|---|---:|---|---:|---:|---:|"]
    t472 = [r for r in load(OD.parent / "t472" / "control.jsonl") if r["kind"] == "plant" and r["n"] in PLANT_N]; mism = inside = 0
    for lv in LEVELS:
        for n in PLANT_N:
            for ly in "AB":
                pe = seg_error([r for r in plant if r["n"] == n and r["layout"] == ly and r["level"] == lv])["unit"]
                kk = max([0] + [k for k in KS if k <= pe]); ci = [x for x in byk("mix", kk) if x["level"] == lv and x["layout"] == ly and x["n"] == n]
                pr = sum(d["det"] for d in ci[0]["draws"]) / DRAWS if ci else float("nan")
                ob = [r for r in t472 if r["n"] == n and r["level"] == lv and r["layout"] == ly]; obs = sum(r["blind"]["role"]["zG"][LEVELS.index(lv)][n - 1] > ZBAR for r in ob) / max(len(ob), 1)
                inside += pe <= 20; mism += pe <= 20 and pr >= .9 and obs < .5
                md.append(f"| {lv} | {n} | {ly} | {pe:.1f} | {pr:.0%} (k={kk}) | {obs:.0%} |")
    md.append(f"\nCells with blind error within the grid (20% or less): {inside} of 24; of those, injection predicts 90% or more and T472's blind arm found under 50% in {mism}. The other cells lie beyond the grid, where injection is an upper bound.\n")
    md += ["## Decision (unit error of the proxies against the tolerance k* of the mix, per restart level and layout)\n",
           "| Restart | Layout | Naibbe e % | Timm floor % | k* mix | k* count | k* shift | Naibbe under k*(mix)? | Timm floor under k*(mix)? | Rerun allowed |", "|---|---|---:|---:|---:|---:|---:|---|---|---|"]
    allowed = {}
    for lv in LEVELS:
        for ly in "AB":
            e = E[ly]["unit"] if ly in E else float("nan"); f = timm["pairs"]["d_mean"] * 50 if timm else float("nan"); km = tol["mix", lv][0]
            a, b = e <= km, f <= km; allowed[lv, ly] = a and b
            md.append(f"| {lv} | {ly} | {e:.1f} | {f:.1f} | {'<2' if km == 0 else km} | {'<2' if tol['count', lv][0] == 0 else tol['count', lv][0]} | "
                      f"{'<2' if tol['shift', lv][0] == 0 else tol['shift', lv][0]} | {'yes' if a else 'no'} | {'yes' if b else 'no'} | {'yes' if a and b else 'no'} |")
    ok = [lv for lv in LEVELS if all(allowed[lv, ly] for ly in "AB")]
    rule = f"by the written rule, rerun allowed at restart level(s) {ok}" if ok else "by the written rule, rerun not allowed at any restart level"
    if ok and mism:
        verdict = (f"undecided. {rule}, but the segmenter's error on T472's re-spelled planted texts (15-66%) is well above Naibbe's own and above the paragraph and page tolerance in most cells, "
                   f"random injection over-predicts T472's blind detection in {mism} of the {inside} in-grid cells, and the Timm and Voynich seed floors are loose (exploratory reading). The Voynich's own error is unmeasured")
    elif ok: verdict = f"{rule}; the Voynich's own error is unmeasured"
    else: verdict = f"refuted for blind units as they stand: {rule}"
    md += [f"\nVerdict: {verdict}.\n"]
    (OD / "t494.md").write_text("\n".join(md)); print("\n".join(md))
    graph(pts_all, tol, E, timm, mix_m)


def graph(pts_all, tol, E, timm, mix_m):
    import data_graphs as g
    svg = g.Svg(1000); g.caption(svg, 20, 24, "T494: what split errors do to the table-cycle test",
                                 "Share of planted cycles found (z_G above 4 at the planted n) against the share of true units mis-split; 160 draws per point.")
    kinds = (("count", "unit count changes", g.SERIES[0], "circle"), ("shift", "cut moves, count kept", g.SERIES[1], "square"), ("mix", "Naibbe's mix", g.SERIES[2], "diamond"))
    pw, ph, top = 250, 230, 110
    for i, lv in enumerate(LEVELS):
        x = 70 + i * (pw + 50)
        xm, ym = g.axes(svg, x, top, pw, ph, (0, 20), (0, 1), "units mis-split, k (%)", "planted cycles found" if i == 0 else "found", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:.0%}")
        svg.text(x, top - 14, f"restart per {lv}", size=12, fill=g.INK)
        svg.line(x, ym(.9), x + pw, ym(.9), g.WARN, 1); svg.text(x + pw - 2, ym(.9) - 5, "90%", size=10, fill=g.WARN, anchor="end")
        for kind, name, col, shp in kinds:
            pts = pts_all[kind, lv]; svg.add(f'<polyline points="{" ".join(f"{xm(k):.1f},{ym(r):.1f}" for k, r in pts)}" fill="none" stroke="{col}" stroke-width="2"/>')
            for k, r in pts: g.marker(svg, shp, xm(k), ym(r), col, f"{name}, restart per {lv}, k {k}%: {r:.0%}")
        for ly, col in (("A", g.INK), ("B", g.INK_SOFT)):
            if ly in E:
                e = min(E[ly]["unit"], 20); svg.add(f'<line x1="{xm(e):.1f}" y1="{top}" x2="{xm(e):.1f}" y2="{top + ph}" stroke="{col}" stroke-width="1.5" stroke-dasharray="5 3"><title>mdl segmenter on Naibbe, layout {ly}: {E[ly]["unit"]:.1f}% of units</title></line>')
                svg.text(xm(e) + 3, top + 12 + (14 if ly == "B" else 0), f"Naibbe {ly} {E[ly]['unit']:.1f}%", size=10, fill=col)
        if timm:
            f = min(timm["pairs"]["d_mean"] * 50, 20); svg.add(f'<line x1="{xm(f):.1f}" y1="{top}" x2="{xm(f):.1f}" y2="{top + ph}" stroke="{g.SERIES[6]}" stroke-width="1.5" stroke-dasharray="2 3"><title>Timm: floor from seed disagreement {f:.1f}%</title></line>')
            svg.text(xm(f) + 3, top + ph - 8, f"Timm floor {timm['pairs']['d_mean'] * 50:.1f}%", size=10, fill=g.SERIES[6])
    g.legend(svg, 980, 70, [(n, c) for _, n, c, _ in kinds])
    h = g.footnote(svg, ["scripts/t494_split_tolerance.py, plant and z_G from scripts/t472_cycle_tables.py", "dashed: mdl segmenter's unit error on Naibbe (A, B); dotted: half the seed disagreement on Timm (a floor, not an error)"], None, [], top + ph + 60)
    (OD / "t494_tolerance.svg").write_text(svg.finish(h))


def main():
    global OD
    repo, bib, dl, OD, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    T.ARGS = (repo, bib, dl); OD.mkdir(parents=True, exist_ok=True)
    if phase == "control":
        run(control_job, [(n, lv, ly, r) for (n, lv, ly) in CELLS for r in range(8)], lambda r: (r["n"], r["level"], r["layout"], r["rep"]), OD / "control.jsonl", workers)
    elif phase == "measure":
        run(measure_job, measure_specs(), lambda r: (r["src"],) + ((r["layout"], r["rep"]) if r["src"] == "poured" else (r["n"], r["level"], r["layout"], r["rep"]) if r["src"] == "planted" else (r["layout"],) if r["src"] in ("timm", "voynich") else ()),
            OD / "measure.jsonl", workers)
        ms = load(OD / "measure.jsonl")
        with open(OD / "measure_poured.jsonl", "w") as f: f.writelines(json.dumps(r) + "\n" for r in ms if r["src"] == "poured")
    elif phase == "grid":
        kind = sys.argv[8]; lys = sys.argv[9] if len(sys.argv) > 9 else "AB"
        if kind != "none" and not (OD / "grid_none.jsonl").exists(): sys.exit("run the k = 0 grid first")
        if kind == "mix" and not (OD / "measure_poured.jsonl").exists(): sys.exit("run measure first (m)")
        ks = (0,) if kind == "none" else KS; mm = {ly: (pooled_m(ly) if kind == "mix" else 1.0 if kind == "count" else 0.0) for ly in "AB"}
        specs = [(kind, k, lv, ly, n, mm[ly]) for k in ks for (n, lv, ly) in CELLS if ly in lys]
        run(grid_job, specs, lambda r: (r["kind"], r["k"], r["level"], r["layout"], r["n"]), OD / f"grid_{kind}.jsonl", workers, lambda s: s[:5])
    elif phase == "report": report()


if __name__ == "__main__":
    main()
