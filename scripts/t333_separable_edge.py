"""T333: separable edge glyph. T331's verbose cipher, but for a share rho of in-line words the junction picks only the first glyph
(kept grammatical by the Voynich's word-start pairs) and the cipher table picks the rest. Scored like T331, plus decode rate.
Usage: t333_separable_edge.py REPO BIBLES WORK DL LAYOUT"""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t250_layout as L250  # noqa: E402
import t331_edge_chained as C  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from scorecard import mean_len, skeleton, structure, traits, words  # noqa: E402
from t229_period import dist  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, one_edit  # noqa: E402
from t234_window_hybrid import ORDER, table_opts  # noqa: E402

T = C.T
RHOS, SEEDS, CTL_RHO = (0, .25, .5, .75, 1), range(7, 12), .5


def start_ratio(V):
    """Initial glyphs (>= 0.5% of non-line-initial words) and the word-start pair ratio C(first, second)."""
    ws = [w for pg in V for para in pg for ln in para for w in ln[1:]]; f = collections.Counter(w[0] for w in ws)
    G = [g for g, v in f.items() if v >= .005 * len(ws)]; c = collections.Counter((w[0], w[1]) for w in ws if len(w) >= 2)
    n = sum(c.values()); cx, cy = collections.Counter(), collections.Counter()
    for (x, y), v in c.items(): cx[x] += v; cy[y] += v
    return G, lambda x, y: (c[(x, y)] + .5) * n / ((cx[x] + 1) * (cy[y] + 1))


def generate(N, toks, sk, scale, ratio, M, G, Cs, beta, gamma, sigma, seed, rho, mu=1, lam=1, phi=1):
    rnd = random.Random(seed); out, i, used, cache = [], 0, [], {}; total = min(sum(n for pg in sk for n, _ in pg), len(toks))

    def choose(tok, cur, c, first_line, prev_open, room):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        sep = bool(cur) and rnd.random() < rho; opts, ws = cache[tok], []
        for w, ts in opts:
            v = 1.0
            for t in ts: v *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * sigma ** 2))
            if cur:
                if not sep and w != cur[-1]: v *= ratio(cur[-1][-1], w[0]) ** beta
                if gamma and any(one_edit(w, p) for p in cur[-3:]): v *= 1 + gamma
                if len(w) > room: v *= phi
            elif prev_open is not None: v *= M(prev_open, w[0]) ** mu
            if first_line: v *= lam ** len(w)
            ws.append(v)
        w = rnd.choices(opts, ws)[0][0]
        if sep and len(w) >= 2 and w != cur[-1]:
            g = rnd.choices(G, [ratio(cur[-1][-1], x) ** beta * Cs(x, w[1]) for x in G])[0]; w = (g,) + tuple(w[1:])
        return w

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


def per_rest(paras):
    rc = collections.defaultdict(set); tok = collections.Counter()
    for p in paras:
        for l in p["lines"]:
            for w in l[1:]:
                if len(w) >= 2: rc[w[1:]].add(w[0]); tok[w[1:]] += 1
    return sum(len(rc[k]) * v for k, v in tok.items()) / sum(tok.values())


def decode_rate(N, TT, used):
    rest = collections.defaultdict(set)
    for u in set(used):
        for w, _ in table_opts(N, u): rest[w[1:]].add(u)
    ws = [w for pg in TT for para in pg for ln in para for w in ln]
    ok = sum((rest.get(w[1:]) == {u}) if len(w) >= 2 else (N.dec_u.get(w) == u) for w, u in zip(ws, used))
    return ok / len(ws)


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, Lg = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]
    rd = Path(sys.argv[3]).parent / "results"
    V = structure(Lg); sk = skeleton(V); ratio = edge_ratio(V); M = C.margin_ratio(V); G, Cs = start_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][Lg]; Bt, Gm, Sg = cfg["beta"], cfg["gamma"], cfg["sigma"]
    hab = dict(lam=1.15 if Lg == "A" else 1.3, phi=1 if Lg == "A" else .05)
    tv, dv = traits(V), dist(V); toks = L250.setup(N, V, "German", bib, dl, Lg); ctl = L250.setup(N, V, "English", bib, dl, Lg)
    T0, _ = L250.generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    gen = lambda tk, seed, rho: generate(N, tk, sk, sc, ratio, M, G, Cs, Bt, Gm, Sg, seed, rho, **hab)
    P = T.build(T.zl_lines(repo), Lg, T.headers(repo)); vr = per_rest(P)
    target = per_rest(C.as_paras(gen(ctl, 99, CTL_RHO)[0])); rec = min(RHOS, key=lambda r: abs(per_rest(C.as_paras(gen(toks, 5, r)[0])) - target))
    fits = {r: per_rest(C.as_paras(gen(toks, 5, r)[0])) for r in RHOS}; best = min(RHOS, key=lambda r: abs(fits[r] - vr))
    out = [f"### Layout {Lg} (T331 settings: beta {Bt}, gamma {Gm}, sigma {Sg}, mu 1, lam {hab['lam']}, phi {hab['phi']}; {len(G)} initial glyphs)\n",
           f"- rho recovery: English at rho {CTL_RHO} gives {target:.2f} first glyphs per rest; recovered rho {rec} ({'PASS' if abs(RHOS.index(rec) - RHOS.index(CTL_RHO)) <= 1 else 'FAIL'})",
           "- Fit on seed 5, first glyphs per rest by rho: " + ", ".join(f"{r}: {v:.2f}" for r, v in fits.items()) + f"; Voynich {vr:.2f} -> rho {best}\n"]
    print("\n".join(out), file=sys.stderr, flush=True)
    vp = C.profile(P, 3)
    out += ["| Model | Scorecard misses (of 18, seeds 7-11) | " + " | ".join(k.replace(" | ", " given ") for k, _ in C.ITEMS) + " | Oddity misses (of 9) | Decode rate |",
            "|---|---:|" + "---:|" * (len(C.ITEMS) + 2), f"| Voynich {Lg} | - | " + " | ".join(f"{vp[k]:.2f}" for k, _ in C.ITEMS) + " | - | - |"]
    sm, pv, om, dr = [], collections.defaultdict(list), [], []
    for seed in SEEDS:
        TT, used = gen(toks, seed, best); _, m = L250.score(TT, tv, dv); sm.append(len(m)); pp = C.profile(C.as_paras(TT), 3)
        for k, _ in C.ITEMS: pv[k].append(pp[k])
        om.append(sum(C.miss(k, kind, pp[k], vp[k]) for k, kind in C.ITEMS)); dr.append(decode_rate(N, TT, used))
        print(f"seed {seed}: scorecard {len(m)} {sorted(m)}, oddity misses {om[-1]}, decode {dr[-1]:.3f}", file=sys.stderr, flush=True)
    out.append(f"| T333 (rho {best}) | {statistics.mean(sm):.1f} ({', '.join(map(str, sm))}) | " + " | ".join(f"{statistics.mean(pv[k]):.2f}" for k, _ in C.ITEMS)
               + f" | {statistics.mean(om):.1f} ({', '.join(map(str, om))}) | {statistics.mean(dr):.3f} |")
    ok = abs(RHOS.index(rec) - RHOS.index(CTL_RHO)) <= 1; lim = 3.9 if Lg == "A" else .5
    sup = statistics.mean(om) <= 1 and statistics.mean(sm) <= lim
    out.append(f"\n- Control {'pass' if ok else 'FAIL'}. Scorecard misses {statistics.mean(sm):.1f} (limit {lim}), oddity misses {statistics.mean(om):.1f} (limit 1). "
               f"Decode rate {statistics.mean(dr):.3f} ({'decodable' if statistics.mean(dr) >= .9 else 'NOT decodable'} by the 90% rule).")
    out.append(f"- Verdict {Lg}: {'control-failed' if not ok else 'supported' if sup else 'refuted'}\n")
    print("\n".join(out))
