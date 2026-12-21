"""T414 part 3: quire bootstrap and leave-one-quire-out around each STRUCTURE item's main statistic, in bits or O/E.
Quires ($Q) are drawn with replacement within A or B (A+B items from all quires); a quire drawn twice gets renamed page ids, so page
strata and line adjacency never join two copies. Nulls inside a draw use NDRAWPERM shuffles (only their mean enters an excess).
Usage: t414_boot.py REPO BIBLES WORK DL OUTDIR ITEMS VARIANTS NDRAW   (ITEMS e.g. 2,4,6,8; VARIANTS e.g. ZL,IT2a)"""
import collections, json, math, random, statistics, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t414_load as TL  # noqa: E402
import t325_oddity_screen as T  # noqa: E402
import t328_gap_junction as G  # noqa: E402
import t357_null_audit as N  # noqa: E402
import t358_vertical_echo as E  # noqa: E402
import t374_end_knows as EK  # noqa: E402
import t375_final_forms as F  # noqa: E402
import t326_opening_key as K  # noqa: E402
import t331_edge_chained as C  # noqa: E402
import t219_core as C219  # noqa: E402
import t225_grid as C225  # noqa: E402
import t367_word_profile as P367  # noqa: E402
import t362_square as Q  # noqa: E402

NDRAWPERM, SEED = 20, 414


def mi2(a, b):
    n = len(a); ca, cb, cab = collections.Counter(a), collections.Counter(b), collections.Counter(zip(a, b))
    return sum(c / n * math.log2(c * n / (ca[x] * cb[y])) for (x, y), c in cab.items())


def perm_within(B, groups, r):
    nb = B[:]
    for idx in groups:
        v = [B[i] for i in idx]; r.shuffle(v)
        for i, x in zip(idx, v): nb[i] = x
    return nb


# ---- data in units of quires -------------------------------------------------------------------------------------------------

def paras_by_quire(repo, layout, qmap):
    rows = T.zl_lines(repo); hdr = T.headers(repo); out = collections.defaultdict(list)
    for p in T.build(rows, layout, hdr): out[qmap[p["page"]]].append(p)
    return out


def L_by_quire(repo, variant, qmap, layout=None):
    out = collections.defaultdict(list)
    for l in G.lines(TL.path(repo, variant)):
        if layout is None or l[0] == layout: out[qmap[l[1]]].append(l)
    return out


def S_by_quire(paras_q):
    """S format (pages -> paragraphs -> lines -> words) per quire, from P-format paragraphs."""
    out = {}
    for q, ps in paras_q.items():
        pages, last = [], None
        for p in ps:
            if p["page"] != last: pages.append([]); last = p["page"]
            pages[-1].append([list(l) for l in p["lines"]])
        out[q] = pages
    return out


def take(units_q, picks, kind):
    """Concatenate the picked quires; the k-th repeat of a quire gets page ids suffixed #k."""
    seen = collections.Counter(); out = []
    for q in picks:
        k = seen[q]; seen[q] += 1; sfx = f"#{k}" if k else ""
        for u in units_q[q]:
            if kind == "P": out.append(dict(u, page=u["page"] + sfx))
            elif kind == "L": out.append((u[0], u[1] + sfx) + tuple(u[2:]))
            else: out.append(u)  # S pages: strata are page positions, so copies are separate pages already
    return out


# ---- statistics ---------------------------------------------------------------------------------------------------------------

def item2(paras, r, nperm):
    """In-line junction: MI(last glyph, next first glyph) excess over a null permuting right words within their own line and place class
    (T327 / T388 c2 null 1), and same-glyph O/E under that null."""
    A, B, g = [], [], collections.defaultdict(list)
    for pi, p in enumerate(paras):
        for li, l in enumerate(p["lines"]):
            n = len(l)
            for k in range(1, n):
                g[(pi, li, T.posclass(k, n))].append(len(A)); A.append(l[k - 1][-1]); B.append(l[k][0])
    groups = list(g.values()); o = mi2(A, B); so = sum(x == y for x, y in zip(A, B)); nm, ns = [], []
    for _ in range(nperm):
        nb = perm_within(B, groups, r); nm.append(mi2(A, nb)); ns.append(sum(x == y for x, y in zip(A, nb)))
    return dict(pairs=len(A), mi=o, excess=o - statistics.mean(nm), same_oe=so / statistics.mean(ns))


def item4(L, r, nperm):
    """Junction across line breaks (bits excess, t328 null: right glyph within page and right-word-last) against in-line pairs at the same n;
    same opening glyph as the line above (O/E, T357 null)."""
    P = G.pairs(L); out = {}
    br = [p for p in P if p[0] == "break"]; sp = [p for p in P if p[0] == "space"]
    def ex(S):
        A = [p[3] for p in S]; B = [p[4] for p in S]; st = collections.defaultdict(list)
        for i, p in enumerate(S): st[(p[1], p[2])].append(i)
        o = G.mi(A, B) / math.log(2); nul = [G.mi(A, perm_within(B, list(st.values()), r)) / math.log(2) for _ in range(nperm)]
        return o - statistics.mean(nul)
    out["break_excess"] = ex(br); out["inline_excess_same_n"] = ex(r.sample(sp, min(len(br), len(sp)))); out["break_pairs"] = len(br)
    out["retention"] = out["break_excess"] / out["inline_excess_same_n"] if out["inline_excess_same_n"] > 0 else float("nan")
    old = N.NPERM; N.NPERM = nperm
    try: out["opening_above_oe"] = N.oe(N.collect(L, r)["margin"], r, lambda w: w[0])[1]
    finally: N.NPERM = old
    return out


def item6(L, r, nperm):
    old = N.NPERM; N.NPERM = nperm
    try: res, pk = E.measure(L, r)
    finally: N.NPERM = old
    return dict(peak=pk, oe0=res[0][1], oe_m2=res[-2][1], oe_p2=res[2][1], n0=res[0][0])


def item8(L, r, nperm):
    s = F.side(EK.tokens(L, "end"), r, nperm)
    return dict(m_line=s["ex"]["line"][0].get("m", 0.0), r_line=s["ex"]["line"][0].get("r", 0.0), m_gap=s["ex"]["gap"][0].get("m", 0.0),
                n_line=s["ex"]["line"][1])


def item3(paras, r, nperm):
    """T335 sep() conditional MI, as bits excess over its own null (paragraph, line class, conditioning value)."""
    feats, pr = C.S.pairings(paras); p = pr["word i -> word i+1"]; A = [a for a, _, _ in p]; B = [b for _, b, _ in p]
    Fg, Lg, Wd = feats["F"], feats["L"], feats["word"]; rest = lambda b: Wd[b][1:] or ("-",)
    keep = [i for i in range(len(p)) if len(Wd[B[i]]) >= 2]
    tests = {"end_F_given_rest": (lambda bb: C.cmi([Lg[A[i]] for i in keep], [Fg[bb[i]] for i in keep], [rest(bb[i]) for i in keep]), lambda i: rest(B[i])),
             "end_rest_given_F": (lambda bb: C.cmi([Lg[A[i]] for i in keep], [rest(bb[i]) for i in keep], [Fg[bb[i]] for i in keep]), lambda i: Fg[B[i]])}
    out = {}
    for k, (f, key) in tests.items():
        g = collections.defaultdict(list)
        for i in keep: g[(p[i][2][0], p[i][2][2], key(i))].append(i)
        out[k] = f(B) - statistics.mean(f(perm_within(B, list(g.values()), r)) for _ in range(nperm))
    return out


def item5(paras, r, nperm):
    old = K.NPERM; K.NPERM = nperm
    try: t = K.test(paras, 0, (2, 5), 6, r.randrange(10**9))
    finally: K.NPERM = old
    return dict(excess=t["mi"] - t["null"], lines=t["lines"])


def item1(S, r, nperm):
    """T225 cells (whole-text null, 3 reps as before) and the pick; T219 both-off minus first-off ratio (whole-text null as before)."""
    g, n = C225.grid(S); best = max(g, key=g.get); b, rr = C219.ratios(S, seed=2 if nperm == 3 else r.randrange(10**9))  # estimate: T219's own seed
    out = {f"a{a}b{b_}": v for (a, b_), v in g.items()}
    out.update(pick_both=float(best[0] >= 1 and best[1] >= 1), t219_diff=rr["both off"] - rr["first off"], t219_both=rr["both off"], t219_first=rr["first off"])
    return out


def item7(units, r, nperm):
    old = Q.NPERM; Q.NPERM = nperm
    try: p = P367.profile(units, r)
    finally: Q.NPERM = old
    return {k: p[k] for k in ("R_es", "R_ee", "R_ss", "within", "es", "ee", "ss", "cov")}


def item9(L, r, nperm):
    """T383a plume -> next word: I(sh vs ch; next word's first glyph | frame) in bits, minus the mean over marks permuted within
    (frame, page), as T383a's null."""
    import t383_context as X
    T = X.tokens(L, X.CLASSES["plume"]); marks = [t["mark"] for t in T]; S = X.strata(T)
    mixed = {t["frame"] for t in T if t["mark"]} & {t["frame"] for t in T if not t["mark"]}
    P = X.prep(T, "next", mixed); o = X.cmi(P, marks)[0]; nul = []
    for _ in range(nperm):
        pm = marks[:]
        for idx in S:
            v = [pm[x] for x in idx]; r.shuffle(v)
            for x, y in zip(idx, v): pm[x] = y
        nul.append(X.cmi(P, pm)[0])
    return dict(next_cmi_excess=(o - statistics.mean(nul)) / math.log(2), slots=len(P["idx"]))


def item10(L, r, nperm):
    """T402 end lock: mean P(word-final | last symbol) over 150-word windows (200 random windows), words of 2+ glyphs."""
    import t402_end_lock as EL
    return dict(end_lock=EL.windows([tuple(w) for l in L for w in l[2]], r))


ITEMS = {  # item: (data kind, per-layout or A+B, estimate perms, function)
    "2": ("P", "AB", 200, item2), "3": ("P", "AB", 100, item3), "4": ("L", "AB", 200, item4), "5": ("P", "AB", 1000, item5),
    "6": ("L", "all", 1000, item6), "8": ("L", "all", 500, item8), "1": ("S", "AB", 3, item1), "7": ("P", "AB", 20, item7),
    "9": ("L", "all", 300, item9), "10": ("L", "AB", 0, item10)}


def interval(est, xs):
    xs = sorted(x for x in xs if x == x); n = len(xs)
    if not n: return {}
    q = lambda p: xs[min(n - 1, max(0, int(round(p * (n - 1)))))]
    return dict(est=est, mean=statistics.mean(xs), pct=[q(.025), q(.975)], basic=[2 * est - q(.975), 2 * est - q(.025)], n=n)


def run(units_q, kind, fn, est_perm, ndraw, label, log):
    qs = sorted(units_q); r = random.Random(f"{SEED}-{label}")
    data = lambda picks: take(units_q, picks, kind)
    est = fn(data(qs), random.Random(f"{SEED}-{label}-est"), est_perm); t0 = time.time()
    loqo = {q: fn(data([x for x in qs if x != q]), random.Random(f"{SEED}-{label}-lo-{q}"), NDRAWPERM) for q in qs}
    draws = []
    for i in range(ndraw):
        picks = sorted(r.choice(qs) for _ in qs); draws.append(fn(data(picks), random.Random(f"{SEED}-{label}-{i}"), NDRAWPERM))
        if i in (0, 9, 99) or (i + 1) % 200 == 0: print(f"{label}: draw {i + 1}/{ndraw}, {time.time() - t0:.0f}s", file=log, flush=True)
    keys = [k for k, v in est.items() if isinstance(v, (int, float))]
    summ = {k: dict(interval(est[k], [d[k] for d in draws]), loqo_min=min(v[k] for v in loqo.values()), loqo_max=max(v[k] for v in loqo.values()),
                    loqo_argmin=min(loqo, key=lambda q: loqo[q][k]), loqo_argmax=max(loqo, key=lambda q: loqo[q][k])) for k in keys}
    return dict(label=label, quires=qs, est=est, summary=summ, loqo=loqo, draws=draws)


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, od = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); od.mkdir(parents=True, exist_ok=True)
    items, variants, ndraw = sys.argv[6].split(","), sys.argv[7].split(","), int(sys.argv[8])
    for var in variants:
        TL.use(var); qmap = TL.quires(repo, var)
        for it in items:
            kind, scope, ep, fn = ITEMS[it]
            for layout in (("A", "B") if scope == "AB" else (None,)):
                label = f"item{it}_{var}_{layout or 'AB'}"; fp = od / f"boot_{label}.json"
                if fp.exists(): continue
                if kind == "L": uq = L_by_quire(repo, var, qmap, layout)
                elif kind == "P": uq = paras_by_quire(repo, layout, qmap)
                else: uq = S_by_quire(paras_by_quire(repo, layout, qmap))
                if it == "7": uq = {q: [dict(page=p["page"], sec=p["sec"], lines=[[tuple(w) for w in l if w] for l in p["lines"]]) for p in ps] for q, ps in uq.items()}
                res = run(uq, kind, fn, ep, ndraw, label, sys.stderr); fp.write_text(json.dumps(res, default=str))
                print(label, json.dumps({k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items() if kk in ("est", "basic", "pct", "loqo_min", "loqo_max")} for k, v in res["summary"].items()}, default=str), flush=True)
