"""T260 (steps vs drift: spikiness K) and T261 (word-trigger determinism), with generator controls.
Usage: t260_steps.py REPO BIBLES WORK DL LAYOUT"""
import json, math, random, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, one_edit  # noqa: E402
from t234_window_hybrid import table_opts, ORDER  # noqa: E402
from t250_layout import setup  # noqa: E402
from t253_pages import features  # noqa: E402
from t254_page_offset import HABITS  # noqa: E402
from t259_separation import streams, SD_U  # noqa: E402

CHUNK = 118
SEEDS = (7, 8, 9)

def generate(N, toks, sk, scale, ratio, beta, gamma, sigma, seed, delta=1, lam=1, phi=1, mode="smooth", G=600.0, tc=CHUNK, wrate=1 / CHUNK, tau=1.0, ssig=.75, trig=None):
    rnd = random.Random(seed); prnd = random.Random(seed + 1000); grnd = random.Random(777); T, i, used, cache = [], 0, [], {}
    total = min(sum(n for pg in sk for n, _ in pg), len(toks)); gear, wh, h, changes = {}, {}, 0, 0
    thr, wthr = int(2 ** 32 / G), int(2 ** 32 * wrate)
    u, le = prnd.uniform(0, 5), prnd.gauss(0, tau); sg = sigma if mode == "smooth" else ssig

    def g32(x):
        if x not in gear: gear[x] = grnd.getrandbits(32)
        return gear[x]

    def whash(y):
        if y not in wh:
            hh = 0
            for x in y: hh = ((hh << 1) + g32(x)) & 0xFFFFFFFF
            wh[y] = hh
        return wh[y]

    def choose(tok, cur, c, first_line, prev_open, room, e):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        opts, ws = cache[tok], []
        for w, ts in opts:
            v = e ** w.count("e")
            for t in ts: v *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * sg ** 2))
            if cur:
                v *= ratio(cur[-1][-1], w[0]) ** beta
                if gamma and any(one_edit(w, p) for p in cur[-3:]): v *= 1 + gamma
                if len(w) > room: v *= phi
            elif prev_open is not None and w[0] == prev_open: v *= delta
            if first_line: v *= lam ** len(w)
            ws.append(v)
        return rnd.choices(opts, ws)[0][0]

    for pg_sk in sk:
        if i + sum(n for n, _ in pg_sk) > len(toks): break
        pg, prev_open = [], None
        for n, wd in pg_sk:
            lines, cur, cl = [], [], 0; width = wd * scale
            for tok in toks[i:i + n]:
                c = 5 * len(used) / total if mode == "smooth" else u; e = 1.0 if mode == "smooth" else math.exp(le)
                y = choose(tok, cur, c, not lines, prev_open if not cur else None, width - cl, e)
                if cur and cl + len(y) > width:
                    lines.append(cur); prev_open = cur[0][0]; cur, cl = [], 0; y = choose(tok, cur, c, False, prev_open, width, e)
                cur.append(y); cl += len(y); used.append(tok)
                if mode == "cdc":
                    for x in (*y, " "):
                        h = ((h << 1) + g32(x)) & 0xFFFFFFFF
                        if h < thr: u, le = prnd.uniform(0, 5), prnd.gauss(0, tau); changes += 1
                elif mode == "word" and ((y in trig) if trig else whash(y) < wthr): u, le = prnd.uniform(0, 5), prnd.gauss(0, tau); changes += 1
                elif mode == "ou":
                    u += (2.5 - u) / tc + prnd.gauss(0, SD_U * math.sqrt(2 / tc)); le += -le / tc + prnd.gauss(0, tau * math.sqrt(2 / tc))
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        T.append(pg)
    return T, changes

class Stats:
    def __init__(self, pages):
        allw = [w for p in pages for w in p]; self.F = list(features(allw).values()); self.nf = len(self.F)
        self.vec = {w: [f(w) for f in self.F] for w in set(allw)}
        self.sd2 = [statistics.pvariance([self.vec[w][j] for w in allw]) or 1 for j in range(self.nf)]

    def prefix(self, p):
        S1 = [[0.0] * (len(p) + 1) for _ in range(self.nf)]; S2 = [[0.0] * (len(p) + 1) for _ in range(self.nf)]
        for j in range(self.nf):
            a1, a2 = S1[j], S2[j]
            for k, w in enumerate(p): x = self.vec[w][j]; a1[k + 1] = a1[k] + x; a2[k + 1] = a2[k] + x * x
        return S1, S2

    def R(self, P, i, j, b):
        S1, S2 = P; o = nl = 0.0
        for f in range(self.nf):
            sa = S1[f][i + b] - S1[f][i]; sb = S1[f][j + b] - S1[f][j]; s2 = S2[f][i + b] - S2[f][i] + S2[f][j + b] - S2[f][j]
            m = (sa + sb) / (2 * b); var = s2 / (2 * b) - m * m; o += (sa / b - sb / b) ** 2 / self.sd2[f]; nl += 4 * var / (2 * b - 1) / self.sd2[f]
        return o / nl if nl > 0 else None

def adjacent(st, pages, b=40, step=20):
    out = []
    for p in pages:
        P = st.prefix(p); out.append([r for r in (st.R(P, i, i + b, b) for i in range(0, len(p) - 2 * b + 1, step)) if r is not None])
    return out

def spikiness(pages, reps=20, boot=500):
    st = Stats(pages); real = adjacent(st, pages); rnd = random.Random(4); null = []
    for _ in range(reps):
        for r in adjacent(st, [rnd.sample(p, len(p)) for p in pages]): null += r
    m0, v0 = statistics.mean(null), statistics.pvariance(null)

    def K(rs):
        flat = [r for x in rs for r in x]; m = statistics.mean(flat) - m0; v = statistics.pvariance(flat) - v0
        return m, v, (v / m ** 2 if m > .005 else float("nan"))
    m, v, k = K(real); br = random.Random(9); bs = [K([real[br.randrange(len(real))] for _ in real])[2] for _ in range(boot)]
    bs = [x for x in bs if x == x]; return {"m": m, "v": v, "K": k, "se": statistics.pstdev(bs) if len(bs) > 10 else float("nan"), "pairs": sum(map(len, real))}

def trigger(pages, reps=200, b=24, min_n=8):
    st = Stats(pages); obs = []  # (page, word, R)
    for pi, p in enumerate(pages):
        P = st.prefix(p)
        for t in range(b, len(p) - b - 2 + 1):
            r = st.R(P, t - b, t + 2, b)
            if r is not None: obs.append((pi, p[t], r))

    def corr(rows):
        s = [defaultdict(list), defaultdict(list)]
        for pi, w, r in rows: s[pi % 2][w].append(r)
        ks = [w for w in s[0] if len(s[0][w]) >= min_n and len(s[1].get(w, [])) >= min_n]
        if len(ks) < 10: return float("nan"), len(ks), []
        x = [statistics.mean(s[0][w]) for w in ks]; y = [statistics.mean(s[1][w]) for w in ks]
        top = sorted(ks, key=lambda w: -(statistics.mean(s[0][w]) + statistics.mean(s[1][w])))[:6]
        return statistics.correlation(x, y), len(ks), [(w, statistics.mean(s[0][w]), statistics.mean(s[1][w]), len(s[0][w]) + len(s[1][w])) for w in top]
    r, n, top = corr(obs); rnd = random.Random(6); byp = defaultdict(list)
    for o in obs: byp[o[0]].append(o)
    null = []
    for _ in range(reps):
        rows = []
        for pi, os in byp.items():
            rs = [o[2] for o in os]; rnd.shuffle(rs); rows += [(pi, o[1], x) for o, x in zip(os, rs)]
        null.append(corr(rows)[0])
    null = [x for x in null if x == x]; p = (1 + sum(x >= r for x in null)) / (len(null) + 1)
    return {"r": r, "types": n, "p": p, "top": top, "positions": len(obs)}

def repeat32(V):
    s = " ".join("".join(w) for pg in V for para in pg for ln in para for w in ln); ctx = Counter(); pos = [k for k, ch in enumerate(s) if ch == " "]
    keys = [s[max(0, k - 32):k] for k in pos if k >= 32]; ctx.update(keys)
    return sum(ctx[k] >= 2 for k in keys) / len(keys), sum(1 for k in ctx if ctx[k] >= 2)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]
    rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    toks = setup(N, V, "German", bib, dl, L)
    T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    G = CHUNK * (mean_len(words(V)) + 1); vs = streams(V)
    rep, nrep = repeat32(V)
    res = {"Voynich": {"spike": spikiness(vs), "trig": trigger(vs)}}; print(f"{L} Voynich done", file=sys.stderr, flush=True)
    for mode in ("smooth", "cdc", "ou", "word"):
        pages, trs, ch = [], [], []
        for seed in SEEDS:
            T, c = generate(N, toks, sk, sc, ratio, Bt, Gm, S, seed, mode=mode, G=G, **hab); st_ = streams(T); pages += st_; trs.append(trigger(st_, reps=50)); ch.append(c)
        res[mode.upper()] = {"spike": spikiness(pages), "trig": {"r": statistics.mean(t["r"] for t in trs), "rs": [t["r"] for t in trs], "types": trs[0]["types"],
                                                                 "p": statistics.mean(t["p"] for t in trs)}, "changes": statistics.mean(ch)}
        print(f"{L} {mode} done", file=sys.stderr, flush=True)
    sp = {k: v["spike"] for k, v in res.items()}
    out = [f"### Layout {L}: time scale {CHUNK} words; preceding 32-glyph context occurs twice or more at {rep:.1%} of positions ({nrep} distinct repeated contexts)\n",
           "#### T260: spikiness of adjacent 40-word block differences\n", "| Text | Pairs | Mean excess m | Variance excess v | Spikiness K = v / m^2 | SE | State changes |\n|---|---:|---:|---:|---:|---:|---:|"]
    for k in ("Voynich", "SMOOTH", "CDC", "OU"):
        s = sp[k]; out.append(f"| {k} | {s['pairs']} | {s['m']:.3f} | {s['v']:.4f} | {s['K']:.1f} | {s['se']:.1f} | {res[k].get('changes', '-') if k != 'Voynich' else '-'} |")
    se_d = math.hypot(sp["CDC"]["se"], sp["OU"]["se"]); z = (sp["CDC"]["K"] - sp["OU"]["K"]) / se_d
    out.append(f"\n- Control: (K_CDC - K_OU) / SE = {z:.1f} -> {'PASS' if z >= 2 else 'FAIL'}")
    sv = sp["Voynich"]; zo = (sv["K"] - sp["OU"]["K"]) / math.hypot(sv["se"], sp["OU"]["se"]); zc = (sv["K"] - sp["CDC"]["K"]) / math.hypot(sv["se"], sp["CDC"]["se"])
    zc2 = (sp["CDC"]["K"] - sv["K"]) / math.hypot(sv["se"], sp["CDC"]["se"])
    v260 = "step-like" if zo >= 2 and abs(zc) < 2 else "drift-like" if zc2 >= 2 and abs(zo) < 2 else "undecided"
    out.append(f"- Voynich K {sv['K']:.1f}: vs OU {zo:+.1f} SE, vs CDC {zc:+.1f} SE -> {v260 if z >= 2 else 'no verdict (control failed)'}\n")
    out += ["#### T261: do the same words precede style jumps on odd and even pages?\n", "| Text | Word types | Split-half r | p (within-page shuffle) | State changes |\n|---|---:|---:|---:|---:|"]
    for k in ("Voynich", "SMOOTH", "OU", "CDC", "WORD"):
        t = res[k]["trig"]; rs = f" ({', '.join(f'{x:.2f}' for x in t['rs'])})" if "rs" in t else ""
        out.append(f"| {k} | {t['types']} | {t['r']:.2f}{rs} | {t['p']:.3f} | {res[k].get('changes', '-') if k != 'Voynich' else '-'} |")
    base = max(res["OU"]["trig"]["r"], res["SMOOTH"]["trig"]["r"]); cg = res["WORD"]["trig"]["r"] - base; tv = res["Voynich"]["trig"]; ex = tv["r"] - base
    v261 = "word-triggered" if ex >= .15 and tv["p"] < .05 else "no word trigger" if ex < .05 else "undecided"
    out.append(f"\n- Control: r_WORD - max(r_OU, r_SMOOTH) = {cg:+.2f} -> {'PASS' if cg >= .15 else 'FAIL'}")
    out.append(f"- Voynich excess {ex:+.2f}, p {tv['p']:.3f} -> {v261 if cg >= .15 else 'no verdict (control failed)'}")
    out.append("- Voynich words followed by the largest jumps (mean R odd / even pages, uses): " + "; ".join(f"{''.join(w)} {a:.2f}/{b:.2f} ({n})" for w, a, b, n in tv["top"]))
    print("\n".join(out) + "\n")
