"""T331: edge-chained verbose cipher. T250's German window hybrid plus a margin order for line openings and copy-repeats
that skip the junction; scored on the 18-trait scorecard and the nine T327 oddities.
Usage: t331_edge_chained.py REPO BIBLES WORK DL LAYOUT"""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import vx  # noqa: E402
import t250_layout as L250  # noqa: E402
import t326_opening_key as K  # noqa: E402
import t327_oddity_screen2 as S  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from scorecard import mean_len, skeleton, structure, traits, words  # noqa: E402
from t229_period import dist  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, one_edit  # noqa: E402
from t234_window_hybrid import ORDER, table_opts  # noqa: E402

T = S.T
MUS, SEEDS, CTL_MU = (0, 1, 2, 3), range(7, 12), 2
ITEMS = [("junction", "z"), ("junction_same", "oe"), ("break_junction", "z"), ("margin", "z"), ("margin_same", "oe"), ("repeat_word", "oe"),
         ("ends agree | next F", "z"), ("end -> next core | next F", "z"), ("opening key", "z")]


def margin_ratio(V):
    c = collections.Counter((a[0][0], b[0][0]) for pg in V for para in pg for a, b in zip(para, para[1:]) if a and b)
    n = sum(c.values()); cx, cy = collections.Counter(), collections.Counter()
    for (x, y), v in c.items(): cx[x] += v; cy[y] += v
    return lambda x, y: (c[(x, y)] + .5) * n / ((cx[x] + 1) * (cy[y] + 1))


def generate(N, toks, sk, scale, ratio, M, beta, gamma, sigma, seed, mu=0, copy=False, delta=1, lam=1, phi=1):
    """T250's generator; at a line start the option is weighted by M(opening above, its first glyph)^mu (or T250's delta when mu is 0);
    with copy, writing the previous word again skips the junction weight."""
    rnd = random.Random(seed); out, i, used, cache = [], 0, [], {}; total = min(sum(n for pg in sk for n, _ in pg), len(toks))

    def choose(tok, cur, c, first_line, prev_open, room):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        opts, ws = cache[tok], []
        for w, ts in opts:
            v = 1.0
            for t in ts: v *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * sigma ** 2))
            if cur:
                if not (copy and w == cur[-1]): v *= ratio(cur[-1][-1], w[0]) ** beta
                if gamma and any(one_edit(w, p) for p in cur[-3:]): v *= 1 + gamma
                if len(w) > room: v *= phi
            elif prev_open is not None: v *= M(prev_open, w[0]) ** mu if mu else (delta if w[0] == prev_open else 1)
            if first_line: v *= lam ** len(w)
            ws.append(v)
        return rnd.choices(opts, ws)[0][0]

    for pg_sk in sk:
        if i + sum(n for n, _ in pg_sk) > len(toks): break
        pg, prev_open = [], None
        for n, wd in pg_sk:
            lines, cur, cl = [], [], 0; width = wd * scale
            for tok in toks[i:i + n]:
                c = 5 * len(used) / total; y = choose(tok, cur, c, not lines, prev_open if not cur else None, width - cl)
                if cur and cl + len(y) > width:
                    lines.append(cur); prev_open = cur[0][0]; cur, cl = [], 0; y = choose(tok, cur, c, False, prev_open, width)
                cur.append(y); cl += len(y); used.append(tok)
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        out.append(pg)
    return out, used


def as_paras(TT):
    out = []
    for pi, pg in enumerate(TT):
        for para in pg:
            lines = [l for l in ([tuple(vx.glyphs(w)) if isinstance(w, str) else tuple(w) for w in l] for l in para) if l]
            if lines: out.append(dict(page=f"m{pi}", sec=None, lines=lines))
    return out


def cmi(xs, ys, zs):
    by = collections.defaultdict(list)
    for x, y, z in zip(xs, ys, zs): by[z].append((x, y))
    n = len(xs); s = 0.0
    for v in by.values():
        c = collections.Counter(v); a = collections.Counter(x for x, _ in v); b = collections.Counter(y for _, y in v); m = len(v)
        s += m / n * sum(k / m * math.log2(k * m / (a[x] * b[y])) for (x, y), k in c.items())
    return s


def cond(paras, seed, nperm=100):
    feats, pr = S.pairings(paras); p = pr["word i -> word i+1"]; A = [a for a, _, _ in p]; B = [b for _, b, _ in p]
    F, L, Wd = feats["F"], feats["L"], feats["word"]; r = random.Random(seed)
    core = lambda b: Wd[b][1:-1] if len(Wd[b]) > 2 else ("-",)
    tests = {"ends agree | next F": (lambda bb: cmi([L[a] for a in A], [L[b] for b in bb], [F[b] for b in bb]), lambda i: F[B[i]]),
             "end -> next core | next F": (lambda bb: cmi([L[a] for a in A], [core(b) for b in bb], [F[b] for b in bb]), lambda i: F[B[i]])}
    out = {}
    for k, (f, key) in tests.items():
        g = collections.defaultdict(list)
        for i, (_, _, s) in enumerate(p): g[(s[0], s[2], key(i))].append(i)
        o = f(B); nul = []
        for _ in range(nperm):
            nb = B[:]
            for idx in g.values():
                v = [B[i] for i in idx]; r.shuffle(v)
                for i, x in zip(idx, v): nb[i] = x
            nul.append(f(nb))
        out[k] = (o - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9)
    return out


def profile(paras, seed):
    R = {(d["pairing"], d["fx"], d["fy"]): d for d in T.screen(paras, seed)}
    g = lambda k: R[k]; j = g(("word i -> word i+1", "L", "F")); m = g(("line start -> next line start", "F", "F")); rw = g(("word i -> word i+1", "word", "word"))
    pr = dict(junction=j["mi_z"], junction_same=j["same_O"] / j["same_E"], break_junction=g(("line end -> next line start", "L", "F"))["mi_z"],
              margin=m["mi_z"], margin_same=m["same_O"] / m["same_E"], repeat_word=rw["same_O"] / rw["same_E"])
    pr.update(cond(paras, seed)); pr["opening key"] = K.test(paras, 0, (2, 5), 6, seed)["z"]
    return pr


def margin_z(paras, seed, nperm=200):
    feats, pr = S.pairings(paras); p = pr["line start -> next line start"]; A = [a for a, _, _ in p]; B = [b for _, b, _ in p]; F = feats["F"]
    g = collections.defaultdict(list)
    for i, (_, _, s) in enumerate(p): g[s].append(i)
    f = lambda bb: T.mi(collections.Counter(zip([F[a] for a in A], [F[b] for b in bb]))); o = f(B); r = random.Random(seed); nul = []
    for _ in range(nperm):
        nb = B[:]
        for idx in g.values():
            v = [B[i] for i in idx]; r.shuffle(v)
            for i, x in zip(idx, v): nb[i] = x
        nul.append(f(nb))
    return (o - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9)


def miss(k, kind, v, t): return abs(v - t) > (max(3.0, .3 * abs(t)) if kind == "z" else .10)


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, Lg = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]
    rd = Path(sys.argv[3]).parent / "results"
    V = structure(Lg); sk = skeleton(V); ratio = edge_ratio(V); M = margin_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][Lg]; Bt, G, Sg = cfg["beta"], cfg["gamma"], cfg["sigma"]
    hab = dict(lam=1.15 if Lg == "A" else 1.3, phi=1 if Lg == "A" else .05)
    tv, dv = traits(V), dist(V); toks = L250.setup(N, V, "German", bib, dl, Lg); ctl = L250.setup(N, V, "English", bib, dl, Lg)
    T0, _ = L250.generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    gen = lambda tk, seed, **kw: as_paras(generate(N, tk, sk, sc, ratio, M, Bt, G, Sg, seed, **dict(hab, **kw))[0])
    P = T.build(T.zl_lines(repo), Lg, T.headers(repo)); vz = margin_z(P, 3)
    target = margin_z(gen(ctl, 99, mu=CTL_MU, copy=True), 3)
    rec = min(MUS, key=lambda m: abs(margin_z(gen(toks, 5, mu=m, copy=True), 3) - target))
    fits = {m: margin_z(gen(toks, 5, mu=m, copy=True), 3) for m in MUS}; best = min(MUS, key=lambda m: abs(fits[m] - vz))
    out = [f"### Layout {Lg} (German window hybrid, beta {Bt}, gamma {G}, sigma {Sg}, lam {hab['lam']}, phi {hab['phi']})\n",
           f"- Margin order recovery: English at mu {CTL_MU} gives margin z {target:.2f}; recovered mu {rec} ({'PASS' if abs(rec - CTL_MU) <= 1 else 'FAIL'})",
           f"- Fit on seed 5: margin z by mu " + ", ".join(f"{m}: {z:.1f}" for m, z in fits.items()) + f"; Voynich {vz:.1f} -> mu {best}\n"]
    print("\n".join(out), file=sys.stderr, flush=True)
    vp = profile(P, 3)
    configs = [("T250 (avoid repeat at margin, delta .3)", dict(mu=0, delta=.3)), (f"+ copy-repeats", dict(mu=0, delta=.3, copy=True)),
               (f"+ margin order (mu {best})", dict(mu=best)), (f"T331: margin order + copy-repeats", dict(mu=best, copy=True))]
    head = "| Model | Scorecard misses (of 18, seeds 7-11) | " + " | ".join(k.replace(" | ", " given ") for k, _ in ITEMS) + " | Oddity misses (of 9) |"
    out += [head, "|---|---:|" + "---:|" * (len(ITEMS) + 1), f"| Voynich {Lg} | - | " + " | ".join(f"{vp[k]:.2f}" for k, _ in ITEMS) + " | - |"]
    res = {}
    for name, kw in configs:
        sm, pv, om = [], collections.defaultdict(list), []
        for seed in SEEDS:
            TT, _ = generate(N, toks, sk, sc, ratio, M, Bt, G, Sg, seed, **dict(hab, **kw)); _, m = L250.score(TT, tv, dv); sm.append(len(m))
            pp = profile(as_paras(TT), 3)
            for k, _ in ITEMS: pv[k].append(pp[k])
            om.append(sum(miss(k, kind, pp[k], vp[k]) for k, kind in ITEMS))
        res[name] = (statistics.mean(sm), statistics.mean(om))
        out.append(f"| {name} | {statistics.mean(sm):.1f} ({', '.join(map(str, sm))}) | " + " | ".join(f"{statistics.mean(pv[k]):.2f}" for k, _ in ITEMS)
                   + f" | {statistics.mean(om):.1f} ({', '.join(map(str, om))}) |")
        print(out[-1], file=sys.stderr, flush=True)
    base, full = res[configs[0][0]], res[configs[-1][0]]
    ok = abs(rec - CTL_MU) <= 1; sup = full[1] <= 1 and full[0] <= base[0] + .5
    out.append(f"\n- Control {'pass' if ok else 'FAIL'}. T331 scorecard misses {full[0]:.1f} (T250 {base[0]:.1f}), oddity misses {full[1]:.1f} (T250 {base[1]:.1f}).")
    out.append(f"- Verdict {Lg}: {'control-failed' if not ok else 'supported' if sup else 'refuted'}\n")
    print("\n".join(out))
