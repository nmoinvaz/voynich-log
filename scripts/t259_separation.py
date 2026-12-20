"""T259: block distance vs separation inside pages (plateau = chunks or bounded drift; growth = open drift), with controls.
Usage: t259_separation.py REPO BIBLES WORK DL LAYOUT -> results/t259_LAYOUT.json and markdown on stdout"""
import json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, one_edit  # noqa: E402
from t234_window_hybrid import table_opts, ORDER  # noqa: E402
from t250_layout import setup  # noqa: E402
from t253_pages import features, cut  # noqa: E402
from t254_page_offset import HABITS  # noqa: E402

B_ = 24
SEPS = list(range(24, 241, 24))
SD_U = 5 / math.sqrt(12)

def generate(N, toks, sk, scale, ratio, beta, gamma, sigma, seed, delta=1, lam=1, phi=1, mode="smooth", bits=8, tc=50.0, tau=1.0, ssig=.75):
    rnd = random.Random(seed); prnd = random.Random(seed + 1000); grnd = random.Random(777); T, i, used, cache = [], 0, [], {}
    total = min(sum(n for pg in sk for n, _ in pg), len(toks)); gear, h = {}, 0
    u, le = prnd.uniform(0, 5), prnd.gauss(0, tau); sg = sigma if mode == "smooth" else ssig; rw_u, rw_e = SD_U / math.sqrt(240), tau / math.sqrt(240)

    def g32(x):
        if x not in gear: gear[x] = grnd.getrandbits(32)
        return gear[x]

    def reflect(x, lo, hi):
        while x < lo or x > hi: x = 2 * lo - x if x < lo else 2 * hi - x
        return x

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
                        if h >> (32 - bits) == 0: u, le = prnd.uniform(0, 5), prnd.gauss(0, tau)
                elif mode == "ou":
                    u += (2.5 - u) / tc + prnd.gauss(0, SD_U * math.sqrt(2 / tc)); le += -le / tc + prnd.gauss(0, tau * math.sqrt(2 / tc))
                elif mode == "rw":
                    u = reflect(u + prnd.gauss(0, rw_u), 0, 5); le = reflect(le + prnd.gauss(0, rw_e), -2 * tau, 2 * tau)
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        T.append(pg)
    return T

def streams(T): return [s for s in ([w for para in pg for ln in [l for l in para if l][1:] for w in ln] for pg in T) if len(s) >= 2 * B_]

def curve(pages, b=B_, step=6, boot=0):
    allw = [w for p in pages for w in p]; F = list(features(allw).values()); nf = len(F); vec = {w: [f(w) for f in F] for w in set(allw)}
    sd2 = [statistics.pvariance([vec[w][j] for w in allw]) or 1 for j in range(nf)]
    per = []  # per page: {s: [obs, null, n]}, adjacent R values
    for p in pages:
        n = len(p); S1 = [[0.0] * (n + 1) for _ in range(nf)]; S2 = [[0.0] * (n + 1) for _ in range(nf)]
        for j in range(nf):
            a1, a2 = S1[j], S2[j]
            for k, w in enumerate(p): x = vec[w][j]; a1[k + 1] = a1[k] + x; a2[k + 1] = a2[k] + x * x
        acc, R = {}, []
        for s in SEPS:
            for i in range(0, n - s - b + 1, step):
                o = nl = 0.0
                for j in range(nf):
                    s1a = S1[j][i + b] - S1[j][i]; s1b = S1[j][i + s + b] - S1[j][i + s]; s2 = S2[j][i + b] - S2[j][i] + S2[j][i + s + b] - S2[j][i + s]
                    ma, mb = s1a / b, s1b / b; m = (s1a + s1b) / (2 * b); var = s2 / (2 * b) - m * m
                    o += (ma - mb) ** 2 / sd2[j]; nl += 4 * var / (2 * b - 1) / sd2[j]
                if nl <= 0: continue
                a = acc.setdefault(s, [0.0, 0.0, 0]); a[0] += o; a[1] += nl; a[2] += 1
                if s == b and i % b == 0: R.append(o / nl)
        per.append((acc, R))

    def agg(idx):
        out = {}
        for k in idx:
            for s, (o, nl, c) in per[k][0].items():
                a = out.setdefault(s, [0.0, 0.0, 0]); a[0] += o; a[1] += nl; a[2] += c
        return {s: (o / nl, c) for s, (o, nl, c) in sorted(out.items()) if c >= 30}
    full = agg(range(len(per))); Rall = [r for _, R in per for r in R]; Cs = []
    if boot:
        br = random.Random(5)
        for _ in range(boot):
            Cs.append(fit(agg([br.randrange(len(per)) for _ in per]))["C"])
    return full, Rall, Cs

def fit(cv):
    S = list(cv); D = [cv[s][0] for s in S]; W = [cv[s][1] for s in S]

    def wls(xs):
        sw = sum(W); mx_ = sum(w * x for w, x in zip(W, xs)) / sw; my = sum(w * d for w, d in zip(W, D)) / sw
        sxx = sum(w * (x - mx_) ** 2 for w, x in zip(W, xs)); g = sum(w * (x - mx_) * (d - my) for w, x, d in zip(W, xs, D)) / sxx if sxx else 0
        n0 = my - g * mx_; return n0, g, sum(w * (d - n0 - g * x) ** 2 for w, x, d in zip(W, xs, D))
    n0, g, rl = wls(S); best = None
    for k in range(61):
        C = 10 ** (1 + 2.3 * k / 60); r = wls([1 - math.exp(-s / C) for s in S])
        if best is None or r[2] < best[3]: best = (C, r[0], r[1], r[2])
    C, N0, A, re_ = best; rng = max(D) - min(D); ms = max(S)
    cls = "flat" if rng < .05 else "plateau" if C <= ms / 2 and re_ <= .8 * rl else "growing" if D[-1] > D[0] else "undecided"
    return {"C": C, "N": N0, "A": A, "g": g, "rss_plateau": re_, "rss_line": rl, "class": cls, "max_s": ms}

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, G, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    toks = setup(N, V, "German", bib, dl, L)
    T0 = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    VW = words(V); chunk = 2 ** 8 / (mean_len(VW) + 1)
    vs = streams(V); lens = [len(s) for s in vs]
    pl = [tuple(w) for w in pliny(dl, set(range(20, 28)))]; tm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    res, rows = {}, []
    full, R, Cs = curve(vs, boot=200); f = fit(full); Cs.sort()
    res["Voynich"] = {"curve": full, "fit": f, "R": R, "C_ci": (Cs[5], Cs[194])}
    for name, pages in (("Timm", cut(tm, lens)), ("Pliny", cut(pl, lens))):
        pages = [p for p in pages if len(p) >= 2 * B_]; cv, R, _ = curve(pages); res[name] = {"curve": cv, "fit": fit(cv), "R": R}
    for mode in ("smooth", "cdc", "ou", "rw"):
        cvs, Rs = [], []
        for seed in (7, 8, 9):
            T = generate(N, toks, sk, sc, ratio, Bt, G, S, seed, mode=mode, tc=chunk, **hab); cv, R, _ = curve(streams(T)); cvs.append(cv); Rs += R
        ss = sorted(set.intersection(*(set(c) for c in cvs))); cv = {s: (statistics.mean(c[s][0] for c in cvs), sum(c[s][1] for c in cvs)) for s in ss}
        res[mode.upper()] = {"curve": cv, "fit": fit(cv), "R": Rs}
        print(f"{L} {mode} done", file=sys.stderr, flush=True)
    rstar = sorted(res["SMOOTH"]["R"])[int(.95 * len(res["SMOOTH"]["R"]))]
    for k in res: res[k]["J"] = sum(r > rstar for r in res[k]["R"]) / len(res[k]["R"]) if res[k]["R"] else float("nan")
    print(f"### Layout {L}: 24-word blocks; gear chunk {chunk:.0f} words (OU time constant the same)\n")
    print("| Text | " + " | ".join(f"s={s}" for s in SEPS) + " | Fit | Plateau length C | Step share J |\n|---|" + "---:|" * len(SEPS) + "---|---:|---:|")
    for k in ("Voynich", "Timm", "Pliny", "SMOOTH", "CDC", "OU", "RW"):
        cv, f = res[k]["curve"], res[k]["fit"]; ci = f" ({res[k]['C_ci'][0]:.0f}-{res[k]['C_ci'][1]:.0f})" if "C_ci" in res[k] else ""
        print(f"| {k} | " + " | ".join(f"{cv[s][0]:.2f}" if s in cv else "" for s in SEPS) + f" | {f['class']} | {f['C']:.0f}{ci} | {res[k]['J']:.3f} |")
    ok = (res["SMOOTH"]["fit"]["class"] == "flat", res["CDC"]["fit"]["class"] == "plateau" and .5 <= res["CDC"]["fit"]["C"] / chunk <= 2,
          res["OU"]["fit"]["class"] == "plateau" and .5 <= res["OU"]["fit"]["C"] / chunk <= 2, res["RW"]["fit"]["class"] == "growing")
    print(f"\n- Controls (SMOOTH flat, CDC plateau, OU plateau, RW growing): {ok} -> {'PASS' if all(ok) else 'FAIL'}")
    jg = res["CDC"]["J"] - res["OU"]["J"]; print(f"- Step test gap J(CDC) - J(OU) = {jg:+.3f} -> {'usable' if jg >= .03 else 'not usable'}; Voynich J {res['Voynich']['J']:.3f}")
    print(f"- Voynich: {res['Voynich']['fit']['class']}, C {res['Voynich']['fit']['C']:.0f} words (95% CI {res['Voynich']['C_ci'][0]:.0f}-{res['Voynich']['C_ci'][1]:.0f})\n")
    for k in res: res[k].pop("R"); res[k]["curve"] = {str(s): v for s, v in res[k]["curve"].items()}
    (rd / f"t259_{L}.json").write_text(json.dumps({"layout": L, "chunk": chunk, "res": res}, indent=1))
