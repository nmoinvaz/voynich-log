"""T414 parts 1 and 2 for items 1 (T219, T225) and 7 (T367): ZL, IT2a and ZL-join, each with the old whole-text partner shuffle
and a within-page one. Whole-text rows call the old functions unchanged; page rows shuffle partners only among pairs of one page.
Usage: t414_p12.py REPO BIBLES WORK DL OUTDIR [VARIANT ...]"""
import collections, json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
import t414_load as TL  # noqa: E402
from anomaly_map import one_off  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len  # noqa: E402
import t219_core as C219  # noqa: E402
import t225_grid as C225  # noqa: E402
import t362_square as Q  # noqa: E402
import t367_word_profile as P367  # noqa: E402
from t215_217_218 import Model4  # noqa: E402
from t221_solver2 import full_bible  # noqa: E402
from t346_decode import bible_u, clean  # noqa: E402


def pair_excess_page(pairs, pgs, reps=5):
    """mx.pair_excess with the second members shuffled only among pairs of the same page."""
    ends = [a for a, _ in pairs]; grp = collections.defaultdict(list); base = 0
    for i, g in enumerate(pgs): grp[g].append(i)
    for s in range(reps):
        r = random.Random(s); st = [b for _, b in pairs]
        for idx in grp.values():
            v = [st[i] for i in idx]; r.shuffle(v)
            for i, x in zip(idx, v): st[i] = x
        base += mx.mi(list(zip(ends, st)))
    return mx.mi(pairs) - base / reps


def pairs_pg(T):
    return [(a, b, k) for k, pg in enumerate(T) for para in pg for ln in para for a, b in zip(ln, ln[1:])]


def ratios_page(T, seed=2, n=4000, draws=10):
    """t219_core.ratios with the within-page null; the same 4,000-pair samples as the old run."""
    wi = pairs_pg(T); n = min(n, len(wi)); rnd = random.Random(seed); base = 0; acc = dict.fromkeys(C219.CUTS, 0)
    for _ in range(draws):
        s = rnd.sample(wi, n); pg = [k for _, _, k in s]; s = [(a, b) for a, b, _ in s]; base += pair_excess_page(s, pg)
        for k, f in C219.CUTS.items(): acc[k] += pair_excess_page([(f(a) or ("-",), f(b) or ("-",)) for a, b in s], pg)
    return base / draws, {k: v / base for k, v in acc.items()}


def grid_page(T):
    """t225_grid.grid with the within-page null."""
    P = [(x, y, k) for x, y, k in pairs_pg(T) if x != y and not one_off(x, y)]; pg = [k for _, _, k in P]
    return {(a, b): pair_excess_page([(C225.cut(x, a, b), C225.cut(y, a, b)) for x, y, _ in P], pg, reps=3) for a, b in C225.GRID}, len(P)


def excess_mi_page(pairs, pgs, rnd):
    """t362_square.excess_mi with partners shuffled only within the same page (natural log, as the old function)."""
    def mi(ps):
        n = len(ps); pc = collections.Counter(ps); a = collections.Counter(x for x, _ in ps); b = collections.Counter(y for _, y in ps)
        return sum(v / n * math.log(v * n / (a[x] * b[y])) for (x, y), v in pc.items())
    xs, ys = [x for x, _ in pairs], [y for _, y in pairs]; grp = collections.defaultdict(list); null = []
    for i, g in enumerate(pgs): grp[g].append(i)
    for _ in range(Q.NPERM):
        ys2 = ys[:]
        for idx in grp.values():
            v = [ys[i] for i in idx]; rnd.shuffle(v)
            for i, x in zip(idx, v): ys2[i] = x
        null.append(mi(list(zip(xs, ys2))))
    return mi(pairs) - sum(null) / Q.NPERM


def profile_page(units, rnd):
    """t367_word_profile.profile with the within-page null for all four excesses."""
    sp, rows, cols, cov, _, _ = Q.symbols(units); rs, cs = set(rows), set(cols)
    cr = lambda p: p if p in rs else "OTHER"; cc = lambda s: s if s in cs else ("EMPTY" if not s else "OTHER")
    pr = {k: [] for k in ("within", "es", "ee", "ss")}; pg = {k: [] for k in pr}
    for u in units:
        for l in u["lines"]:
            ps = [(cr(sp[w][0]), cc(sp[w][1])) for w in l]; pr["within"] += ps; pg["within"] += [u["page"]] * len(ps)
            for a, b in zip(ps, ps[1:]):
                pr["es"].append((a[1], b[0])); pr["ee"].append((a[1], b[1])); pr["ss"].append((a[0], b[0]))
                for k in ("es", "ee", "ss"): pg[k].append(u["page"])
    m = {k: excess_mi_page(v, pg[k], rnd) for k, v in pr.items()}
    return dict(m, cov=cov, **{f"R_{k}": m[k] / m["within"] for k in ("es", "ee", "ss")})


def t219(V, la, null):
    latB = wrap_into(la, skeleton(V["B"]), mean_len(la[:20000]) / mean_len(words(V["B"])))
    f = C219.ratios if null == "whole" else ratios_page; out = {}
    for name, T in (("Latin", latB), ("A", V["A"]), ("B", V["B"])):
        b, r = f(T); out[name] = dict(base=b, **r)
    ok = {L: out[L]["both off"] >= out[L]["first off"] + .3 for L in "AB"}; lat = out["Latin"]["both off"] <= 1.1
    return out, dict(A=ok["A"], B=ok["B"], latin=lat, passed=ok["A"] and ok["B"] and lat)


def t225(V, bw, null):
    n = sum(len(ln) for pg in V["B"] for para in pg for ln in para)
    m4 = Model4(V["B"], bw[200000:200000 + n], 1).generate(3, 27)
    la = [tuple(w) for w in bw[:60000]]; lat = wrap_into(la, skeleton(V["B"]), mean_len(la[:20000]) / mean_len(words(V["B"])))
    f = C225.grid if null == "whole" else grid_page; out = {}
    for name, T in (("Model 4", m4), ("Latin", lat), ("A", V["A"]), ("B", V["B"])):
        g, k = f(T); best = max(g, key=g.get); out[name] = dict(n=k, best=list(best), cells={f"a{a}b{b}": v for (a, b), v in g.items()})
    ctl = out["Model 4"]["best"] == [1, 0] and out["Latin"]["best"] == [0, 0]
    ok = {L: out[L]["best"][0] >= 1 and out[L]["best"][1] >= 1 for L in "AB"}
    return out, dict(controls=ctl, A=ok["A"], B=ok["B"], passed=ctl and ok["A"] and ok["B"])


def t367(repo, bib, null):
    rnd = random.Random(367); out = {}; verdict = {}
    f = P367.profile if null == "whole" else profile_page
    nat_words = {lang: [x for x in (clean(w) for w in bible_u(bib, lang)) if x] for lang in P367.LANGS}
    for layout in "AB":
        units = Q.layout_units(repo, layout); v = f(units, rnd); nat = []
        out[f"Voynich {layout}"] = v
        for lang in P367.LANGS:
            for o in P367.OFFSETS:
                p = f(P367.pour(units, nat_words[lang][o:]), rnd); nat.append(p); out[f"{lang} +{o} {layout}"] = p
        res = {}
        for k in ("R_es", "R_ee", "R_ss"):
            lo, hi = min(p[k] for p in nat), max(p[k] for p in nat)
            res[k] = dict(v=v[k], lo=lo, hi=hi, call="out" if v[k] < lo / 2 or v[k] > hi * 2 else "in" if lo / 1.5 <= v[k] <= hi * 1.5 else "edge")
        calls = [x["call"] for x in res.values()]
        verdict[layout] = dict(res, call="not word-like" if "out" in calls else "word-like" if all(c == "in" for c in calls) else "undecided")
    return out, dict(A=verdict["A"], B=verdict["B"], passed=verdict["A"]["call"] == "word-like" and verdict["B"]["call"] == "word-like")


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, od = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5])
    od.mkdir(parents=True, exist_ok=True); variants = sys.argv[6:] or ["ZL", "IT2a", "ZL-join"]
    la = [tuple(w) for w in vx.bible("Latin")]; bw = full_bible(bib)
    for var in variants:
        TL.use(var); V = {L: structure(L) for L in "AB"}
        for null in ("whole", "page"):
            for name, fn in (("T219", lambda: t219(V, la, null)), ("T225", lambda: t225(V, bw, null)), ("T367", lambda: t367(repo, bib, null))):
                fp = od / f"p12_{var}_{null}_{name}.json"
                if fp.exists(): continue
                res, rule = fn(); fp.write_text(json.dumps(dict(variant=var, null=null, test=name, result=res, rule=rule), default=str, indent=1))
                print(var, null, name, json.dumps(rule, default=str)[:300], flush=True)
