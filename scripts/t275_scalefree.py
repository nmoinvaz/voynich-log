"""T275: is the style drift scale-free? D(s) over 24..12,288 words on the concatenated B stream, log-linear vs one/two-scale fits.
Usage: t275_scalefree.py REPO BIBLES WORK DL"""
import json, math, random, statistics, sys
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
from t268_crosspage import page_streams  # noqa: E402

B = 24
SEPS = [24 * 2 ** j for j in range(10)]

def generate(N, toks, sk, scale, ratio, beta, gamma, sigma, seed, delta=1, lam=1, phi=1, tcs=(), sd=0.8):
    rnd = random.Random(seed); prnd = random.Random(seed + 1000); T, i, used, cache = [], 0, [], {}; xs = [prnd.gauss(0, sd) for _ in tcs]

    def choose(tok, cur, c, first_line, prev_open, room):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        opts, ws = cache[tok], []
        for w, ts in opts:
            v = 1.0
            for t in ts: v *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * sigma ** 2))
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
                c = 2.5 + sum(xs); y = choose(tok, cur, c, not lines, prev_open if not cur else None, width - cl)
                if cur and cl + len(y) > width:
                    lines.append(cur); prev_open = cur[0][0]; cur, cl = [], 0; y = choose(tok, cur, c, False, prev_open, width)
                cur.append(y); cl += len(y); used.append(tok)
                xs = [x - x / tc + prnd.gauss(0, sd * math.sqrt(2 / tc)) for x, tc in zip(xs, tcs)]
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        T.append(pg)
    return T

def dcurve(stream, pairs=3000, seed=4):
    F = list(features(stream).values()); nf = len(F); vec = {w: [f(w) for f in F] for w in set(stream)}
    sd2 = [statistics.pvariance([vec[w][j] for w in stream]) or 1 for j in range(nf)]; n = len(stream)
    S1 = [[0.0] * (n + 1) for _ in range(nf)]; S2 = [[0.0] * (n + 1) for _ in range(nf)]
    for j in range(nf):
        a1, a2 = S1[j], S2[j]
        for k, w in enumerate(stream): x = vec[w][j]; a1[k + 1] = a1[k] + x; a2[k + 1] = a2[k] + x * x
    rnd = random.Random(seed); out = {}
    for s in SEPS:
        if n - s - B < 100: continue
        o = nl = 0.0; c = 0
        for _ in range(pairs):
            i = rnd.randrange(0, n - s - B); j = i + s
            for f in range(nf):
                sa = S1[f][i + B] - S1[f][i]; sb = S1[f][j + B] - S1[f][j]; s2 = S2[f][i + B] - S2[f][i] + S2[f][j + B] - S2[f][j]
                m = (sa + sb) / (2 * B); var = s2 / (2 * B) - m * m; o += ((sa - sb) / B) ** 2 / sd2[f]; nl += 4 * var / (2 * B - 1) / sd2[f]
            c += 1
        out[s] = (o / nl, c)
    return out

def wls(xs, ys, ws):
    sw = sum(ws); mx_ = sum(w * x for w, x in zip(ws, xs)) / sw; my = sum(w * y for w, y in zip(ws, ys)) / sw
    sxx = sum(w * (x - mx_) ** 2 for w, x in zip(ws, xs)); b = sum(w * (x - mx_) * (y - my) for w, x, y in zip(ws, xs, ys)) / sxx if sxx else 0
    a = my - b * mx_; return a, b, sum(w * (y - a - b * x) ** 2 for w, x, y in zip(ws, xs, ys))

def fits(cv):
    S = sorted(cv); D = [cv[s][0] for s in S]; W = [1.0] * len(S); L = [math.log10(s) for s in S]
    a, b, r_log = wls(L, D, W)
    best1 = min((wls([1 - math.exp(-s / C) for s in S], D, W)[2], C) for C in (10 ** (1 + 3.5 * k / 70) for k in range(71)))
    best2 = None
    for C1 in (10 ** (1 + 2 * k / 20) for k in range(21)):
        for C2 in (10 ** (2.5 + 2 * k / 20) for k in range(21)):
            if C2 <= 2 * C1: continue
            X1 = [1 - math.exp(-s / C1) for s in S]; X2 = [1 - math.exp(-s / C2) for s in S]
            # two-regressor least squares via normal equations
            n = len(S); s11 = sum(x * x for x in X1); s22 = sum(x * x for x in X2); s12 = sum(x * y for x, y in zip(X1, X2)); s1 = sum(X1); s2 = sum(X2)
            sy = sum(D); s1y = sum(x * y for x, y in zip(X1, D)); s2y = sum(x * y for x, y in zip(X2, D))
            M = [[n, s1, s2], [s1, s11, s12], [s2, s12, s22]]; v = [sy, s1y, s2y]
            try:
                det = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0]) + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
                if abs(det) < 1e-12: continue
                def rep(col):
                    Mc = [row[:] for row in M]
                    for r in range(3): Mc[r][col] = v[r]
                    return (Mc[0][0] * (Mc[1][1] * Mc[2][2] - Mc[1][2] * Mc[2][1]) - Mc[0][1] * (Mc[1][0] * Mc[2][2] - Mc[1][2] * Mc[2][0]) + Mc[0][2] * (Mc[1][0] * Mc[2][1] - Mc[1][1] * Mc[2][0])) / det
                c0, c1, c2 = rep(0), rep(1), rep(2)
            except ZeroDivisionError:
                continue
            r = sum((y - c0 - c1 * x1 - c2 * x2) ** 2 for y, x1, x2 in zip(D, X1, X2))
            if best2 is None or r < best2[0]: best2 = (r, C1, C2, c1, c2)
    lo = [k for k, s in enumerate(S) if s <= 384]; hi = [k for k, s in enumerate(S) if s >= 384]
    b_lo = wls([L[k] for k in lo], [D[k] for k in lo], [1.0] * len(lo))[1]; b_hi = wls([L[k] for k in hi], [D[k] for k in hi], [1.0] * len(hi))[1]
    sf = r_log <= .5 * best1[0] and abs(b_lo - b_hi) <= .5 * abs(b_lo + b_hi) / 2
    return {"slope": b, "rss_log": r_log, "rss_one": best1[0], "C_one": best1[1], "two": best2, "b_lo": b_lo, "b_hi": b_hi, "scale_free": sf}

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), "B"; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    toks = setup(N, V, "German", bib, dl, L)
    T0 = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    stream = lambda T: [w for p in page_streams(T) for w in p]
    rows = [("Voynich B", stream(V)), ("ONE (drift, 118 words)", stream(generate(N, toks, sk, sc, ratio, Bt, Gm, 1, 7, tcs=(118,), sd=1.4, **hab))),
            ("MULTI (drifts at 30, 300, 3000 words)", stream(generate(N, toks, sk, sc, ratio, Bt, Gm, 1, 7, tcs=(30, 300, 3000), **hab)))]
    print("## T275: is the style drift scale-free?\n\n| Text | " + " | ".join(str(s) for s in SEPS) + " | Slope per tenfold | Slope <=384 / >=384 | RSS log / one-scale | One-scale C | Two-scale C1, C2 | Scale-free |\n|---|" + "---:|" * len(SEPS) + "---:|---|---|---:|---|---|")
    res = {}
    for name, st in rows:
        cv = dcurve(st); f = fits(cv); res[name[:4]] = f; t = f["two"]
        print(f"| {name} | " + " | ".join(f"{cv[s][0]:.2f}" if s in cv else "" for s in SEPS) + f" | {f['slope']:+.3f} | {f['b_lo']:+.3f} / {f['b_hi']:+.3f} | "
              f"{f['rss_log']:.4f} / {f['rss_one']:.4f} | {f['C_one']:.0f} | {t[1]:.0f}, {t[2]:.0f} | {'yes' if f['scale_free'] else 'no'} |", flush=True)
    ok = not res["ONE "]["scale_free"] and res["MULT"]["scale_free"]
    print(f"\n- Controls (ONE not scale-free, MULTI scale-free): {'PASS' if ok else 'FAIL'}; Voynich B scale-free: {res['Voyn']['scale_free'] if ok else 'no verdict'}")
