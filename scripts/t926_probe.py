"""T926 probe: run one producer's sampling step and print digests of what reaches the draws and of the draws.

Usage: PYTHONHASHSEED=N python3 -B t926_probe.py REPO BIBLES SCRIPTS DL OUT UNIT
Prints `UNIT stage digest` lines. Compare two hash seeds with t926_compare.py.
Plain `-B`, not `-I`: -I ignores PYTHONHASHSEED.
"""
import hashlib
import sys
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
SCRIPTS = Path(ARGS[3]).resolve()
sys.path.insert(0, str(SCRIPTS))
REPO, BIBLES, DL, OUT, UNIT = Path(ARGS[1]).resolve(), Path(ARGS[2]).resolve(), Path(ARGS[4]).resolve(), Path(ARGS[5]), ARGS[6]
sys.argv = ARGS[:6]
import numpy as np  # noqa: E402


def dg(x):
    return hashlib.sha256(repr(x).encode()).hexdigest()[:16]


def out(stage, x):
    print(UNIT, stage, dg(x), flush=True)


def stream_rows():
    import t663_lines as lines
    return {k: (main, last) for k, main, last, c in lines.voynich_rows()} if hasattr(lines, "voynich_rows") else None


def zl_blocks():
    import t663_lines as lines
    return {k: blocks for k, blocks in lines.voynich(REPO, DL)}


def u661():
    import t661_load as load_mod
    import t661_sampler as trail
    import t661_runs as runs
    import t661_mass as mass
    data = load_mod.load(REPO, DL)
    out("paragraphs", data)
    for name, paras in data.items():
        samplers = [trail.Sampler(p) for p in paras]
        out(f"{name}.orders", [s.orders for s in samplers])
        out(f"{name}.queues", [list(s.queues.items()) for s in samplers])
        laws, suffix = runs.distributions(samplers)
        out(f"{name}.laws", [sorted(l.items()) for l in laws])
        out(f"{name}.series", runs.series(samplers, 300, Random(661)).tolist())
        rng = Random(2661)
        pmf = suffix[0]
        target = sorted(pmf)[len(pmf) // 2]
        out(f"{name}.plant", [runs.plant(samplers, laws, suffix, target, rng) for _ in range(3)])


def lens_data():
    import t663_lines as lines
    data = {}
    for key, blocks in lines.voynich(REPO, DL):
        rows, terminal, c = lines.collect(blocks, False)
        data[key] = (rows, terminal)
    return data


def v_samples():
    import t687_slope as s7
    data = {}
    for key, blocks in s7.lines.voynich(REPO, DL):
        main, last, c = s7.lines.collect(blocks, False)
        annotated = list(s7.annotate(blocks, False))
        data[key] = (len(main), *s7.select(annotated, ""))
    return data


def u667():
    import t663_length as old
    from statistics import pstdev
    data = lens_data()
    zl = {k: v for k, v in data.items() if k.startswith("ZL3b-")}
    out("rows", zl)
    for key, (rows, last) in zl.items():
        sd = pstdev(x for r in rows for x in r[1])
        out(f"{key}.page_ci", old.page_ci([r[0] for r in rows], [old.d(r[1], sd) for r in rows]))
        samp = [sorted(r[1]) for r in rows]
        rng = Random(663)
        vals = []
        for _ in range(30):
            sh = [w.copy() for w in samp]
            for w in sh:
                rng.shuffle(w)
            vals.append([old.d(w, sd) for w in sh][:50])
        out(f"{key}.shuffles", vals)
        out(f"{key}.controls", old.controls(key, rows, sd, ""))


def u688():
    import t687_slope as s7
    data = v_samples()
    zl = {k: v for k, v in data.items() if k.startswith("ZL3b-")}
    out("samples", zl)
    from statistics import pstdev
    for key, (n, readable, later, main) in zl.items():
        sd = pstdev(x for _, w in main for x in w)
        pages = [p for p, _ in main]
        vals = [s7.slope(w[1:-1], sd) for _, w in main]
        out(f"{key}.page_ci", s7.old.page_ci(pages, vals))
        sigma, z, check = s7.calibrate(key, main, sd, "")
        out(f"{key}.calibrate", (sigma, z, check))


def u697():
    # T697 reuses T688 samples and page_ci on matched lines; probe the matched-line page_ci path.
    import t687_slope as s7
    import t688_slope as s8
    import t697_second as s97
    from statistics import pstdev
    data = v_samples()
    for key in ("ZL3b-A", "ZL3b-B"):
        n, readable, later, main = data[key]
        sd = pstdev(x for _, w in main for x in w)
        keep = s97.matched(main)
        pages = [p for p, _ in keep]
        before, after = s97.local(keep, sd), s97.local(keep, sd, True)
        out(f"{key}.pairs", (s97.page_ci(pages, before), s97.page_ci(pages, after),
                             s97.page_ci(pages, [y - x for x, y in zip(before, after)])))
    out("decision-keys", sorted(s8.DECIDING))


def u704():
    import t704_first as s4
    import t667_length as prior
    import io
    import contextlib
    tagged = {k: list(s4.annotate(blocks)) for k, blocks in s4.lines.voynich(REPO, DL)}
    from statistics import pstdev
    for key in ("ZL3b-A", "ZL3b-B"):
        records = tagged[key]
        sd = pstdev(x for (r, _, _) in records for x in r[1])
        for v in s4.VARIANTS:
            sample, lost = s4.adjust(records, v)
            out(f"{key}.{v}", (s4.summarize(sample, sd)[0], len(lost), len(sample)))


def u672():
    sys.argv = [ARGS[0], str(REPO)]
    import fold
    pages = fold.voynich()
    out("pages", pages)
    t = fold.per_page(pages)
    for name, accs in t.items():
        out(f"{name}.judge", fold.judge(accs))


def u678():
    import t678_hands as h
    import t374_end_knows as e
    path = REPO / "voynich_20261028/data/ZL3b-n.txt"
    by = h.load(path, REPO, "")
    out("groups", {g: len(v) for g, v in by.items()})
    for g in sorted(by):
        if len(by[g]) < h.MIN_LINES:
            continue
        T = h.tokens(by[g], "end")
        out(f"{g}.tokens", T)
        rng = Random(h.SEED)
        S = h.FF.shuffled(T, rng)
        out(f"{g}.shuffled", S)
        out(f"{g}.plant", h.plant(S, rng)[1:])
        out(f"{g}.side", h.side(S, 6780, nperm=20))
        out(f"{g}.bootstrap", h.bootstrap(by[g][:600]))


def u681():
    import t681_gaps as g
    inv, matched = g.inventory(REPO, DL, "")
    out("inventory", inv)
    out("matched", {k: [(zl, o) for zl, o in v] for k, v in matched.items()})
    primary = [row for pair in matched["GC2a"] if (row := g.gaps(pair))]
    out("rows", primary)
    m = g.Margins(primary)
    out("variable", m.variable)
    out("null", [str(x) for x in m.null()])
    rng = Random(68101)
    out("shuffles", [m.shuffle(rng, []) for _ in range(500)])
    for label in ("GC vs ZL", "A", "B"):
        pairs = matched["GC2a"]
        rows = [r for pair in pairs if label not in ("A", "B") or pair[0][2] == label
                if (r := g.gaps(pair[::-1] if label == "GC vs ZL" else pair))]
        mm = g.Margins(rows)
        out(f"{label}.null", [str(x) for x in mm.null()][:2000])


def u700():
    sys.argv = ARGS[:6] + ["probe"]
    import t700_hands as h
    for reading in ("ZL3b",):
        sample = h.t619_sample(reading, "pooled")
        out("t619.strata", sample[0])
        out("t619.plant", [h.next_plant(sample, .1, Random(h.SEED + d)) for d in range(5)])
        tok = h.slot_tokens(reading, "plume", "pooled")
        out("t383.strata", h.tc.strata(tok))
        out("t383.prime_plant", [h.prime_plant(tok, .2, Random(h.SEED + d)) for d in range(3)])
        lay = h.Layout(reading)
        out("layout.greedy", lay.greedy)
        out("layout.thr", lay.thr)
        out("layout.fit", lay.fit)
        L, stream = lay.own("pooled")
        out("own.stream", stream)
        for other, share in (("greedy", .5), ("fit", .5)):
            out(f"mix.{other}", [h.mix_pour(L, stream, h.SEED + d, other, share) for d in range(3)])
        out("gstat", h.A.gstat(h.A.rows_from(lay.words, lay.pages, lay.pairs), Random(h.A.SEED)))
        out("fstat", h.B.fstat(h.B.rows(lay.words, lay.pages, lay.targets), Random(h.B.SEED)))


def u702():
    sys.argv = ARGS[:6] + ["probe"]
    import t702_rho as r
    path = DL / "ivtff/ZL3b-n.txt"
    paras = r.prep(path)
    out("paras", paras)
    sh = r.Shuffles(paras)
    out("groups", {m: (a.tolist(), b.tolist()) for m, (a, b) in sh.g.items()})
    rng = np.random.default_rng(r.SEED)
    out("draws", [np.concatenate(sh.draw(rng)).tolist() for _ in range(100)])
    real = r.openers(paras)
    hp = r.by_page(paras, r.horizontal(paras))
    out("by_page", hp.tolist())
    vert = [k for k in r.PAIRS if r.means(real)[k] >= r.FLOOR]
    ov, ev = r.vertical(real, vert)
    ovp, evp = r.by_page(paras, ov), r.by_page(paras, ev)
    both = [k for k in vert if k in [k2 for k2 in r.PAIRS if hp[:, 1].sum(0)[r.IDX[k2]] >= r.FLOOR]]
    vcol = [vert.index(k) for k in both]
    hcol = r.columns(both)
    out("rho", r.rho_interval(ovp[:, vcol], evp[:, vcol], hp[:, 0][:, hcol], hp[:, 1][:, hcol], np.random.default_rng(r.SEED)))
    strings = r.S.pos.study.shuffled(real, Random(r.SEED * 1000))
    out("shuffled", strings)


def u705():
    sys.argv = ARGS[:6] + ["probe"]
    import t705_break as b
    paras = b.paragraphs(DL / "ivtff/ZL3b-n.txt")
    out("paras", paras)
    by = b.strata(breaks_ := b.breaks(paras))
    out("by", by)
    rng = Random(b.SEED)
    out("null", b.null_of(by, rng))
    fresh = [b.exchanged(by, rng) for _ in range(5)]
    out("fresh", fresh)
    out("plant", [b.plant(f, b.total(f) + 3, rng) for f in fresh])
    ins = b.strata(b.inside(paras))
    out("inside", b.row_of(ins))


def u707():
    sys.argv = ARGS[:6] + ["probe"]
    import t707_position as p
    data = dict(p.readings(REPO, DL))
    out("data", data)
    for part, records in p.edges(data["ZL3b"]).items():
        groups = p.blind(records)
        out(f"{part}.blind", groups)
        rng = Random(707)
        out(f"{part}.null", p.null(groups, rng))
        base = p.exchange(groups, rng)
        out(f"{part}.plant", (p.plant(base, rng, p.total(base) + 2), base))
    pages = {pg: i for i, pg in enumerate(sorted({pg for lg, _, pg, _ in data["ZL3b"]}))}
    rng = Random(1707)
    w = [np.ones(len(pages), dtype=np.int64)] + [np.bincount(rng.choices(range(len(pages)), k=len(pages)), minlength=len(pages)) for _ in range(200)]
    weights = np.stack(w)
    for part, records in p.edges(data["ZL3b"]).items():
        out(f"{part}.bootstrap", p.bootstrap(records, pages, weights))


def u708():
    sys.argv = ARGS[:6] + ["probe"]
    import t708_glance as g
    d = g.prepare(DL, "ZL3b")
    out("by", d["by"])
    out("pages", d["pages"])
    rng = Random(g.SEED)
    out("null", g.B.null_of(d["by"], rng))
    fresh = g.B.exchanged(d["by"], rng)
    out("plant", (g.plant(fresh, g.B.total(fresh) + 3, rng), fresh))
    om = g.open_matrices(d["paras"], d["pageidx"])
    O, E = g.mid_matrices(d["by"], d["pageidx"])
    out("mats", (om[0].tolist(), om[1].tolist(), O.tolist(), E.tolist()))
    cols = [g.idx(k) for k in g.R.SEVEN]
    out("rho", g.R.rho_interval(om[0][:, cols], om[1][:, cols], O[:, cols], E[:, cols], np.random.default_rng(g.SEED)))


def u711():
    sys.argv = ARGS[:6] + ["probe"]
    import t711_gaps as g
    data = g.samples(REPO, DL)
    out("records", {k: v for k, v in data.items()})
    for name, records in data.items():
        pools = g.pools(records, "y+t", 1)
        out(f"{name}.pools", pools)
        sizes = g.margins(pools)
        out(f"{name}.null", g.null(sizes))
        active = g.mobile(sizes)
        rng = Random(1711)
        hits = g.draw(active, rng)
        out(f"{name}.draw", hits)
        out(f"{name}.plant", g.plant(active, hits, rng))
        vals = g.cells(sizes, [sum(a and b for a, b in v) for v in pools.values()])
        out(f"{name}.interval", g.interval(vals))


UNITS = {"T661": u661, "T667": u667, "T672": u672, "T678": u678, "T681": u681, "T688": u688, "T697": u697,
         "T700": u700, "T702": u702, "T704": u704, "T705": u705, "T707": u707, "T708": u708, "T711": u711}

if __name__ == "__main__":
    import os
    print(UNIT, "hashseed", os.environ.get("PYTHONHASHSEED"), "check", hash("a"), flush=True)
    UNITS[UNIT]()
