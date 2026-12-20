"""T265: several drifting style dials (top page-variable Voynich features) on a smooth spelling window.
Usage: t265_dials.py REPO BIBLES WORK DL LAYOUT"""
import json, math, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len, traits  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t229_period import dist  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, one_edit  # noqa: E402
from t234_window_hybrid import table_opts, ORDER  # noqa: E402
from t250_layout import setup, score  # noqa: E402
from t253_pages import features  # noqa: E402
from t254_page_offset import HABITS, flat_pages, near  # noqa: E402
from t255_e_habit import over_all  # noqa: E402
from t259_separation import streams, curve  # noqa: E402

TC = 118
TAUS = (.5, 1, 2, 3, 4, 6)
KEY = (24, 96, 240)

def generate(N, toks, sk, scale, ratio, beta, gamma, sigma, seed, delta=1, lam=1, phi=1, dials=(), tau=0.0, tc=TC):
    rnd = random.Random(seed); prnd = random.Random(seed + 1000); T, i, used, cache, fv = [], 0, [], {}, {}
    total = min(sum(n for pg in sk for n, _ in pg), len(toks)); th = [prnd.gauss(0, tau) if tau else 0.0 for _ in dials]

    def choose(tok, cur, c, first_line, prev_open, room):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        opts, ws = cache[tok], []
        for w, ts in opts:
            v = 1.0
            for t in ts: v *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * sigma ** 2))
            if tau:
                if w not in fv: fv[w] = [f(w) for f in dials]
                v *= math.exp(sum(a * b for a, b in zip(th, fv[w])))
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
                c = 5 * len(used) / total; y = choose(tok, cur, c, not lines, prev_open if not cur else None, width - cl)
                if cur and cl + len(y) > width:
                    lines.append(cur); prev_open = cur[0][0]; cur, cl = [], 0; y = choose(tok, cur, c, False, prev_open, width)
                cur.append(y); cl += len(y); used.append(tok)
                if tau: th = [x - x / tc + prnd.gauss(0, tau * math.sqrt(2 / tc)) for x in th]
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        T.append(pg)
    return T

def style(T): return over_all(flat_pages(T))

def cv(T): return {s: v[0] for s, v in curve(streams(T))[0].items()}

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    tv, dv = traits(V), dist(V); toks = setup(N, V, "German", bib, dl, L); ctl = setup(N, V, "English", bib, dl, L)
    T0 = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    vS, vr, vo = style(V); F = features(words(V)); names = [k for k in vr if not k.startswith("word")][:6]; dials = [F[k] for k in names]; vc = cv(V); keys = [k for k in KEY if k in vc]
    out = [f"### Layout {L}: Voynich page style {vS:.2f}; dials: {', '.join(f'{k} ({vo[k]:.1f})' for k in names)}; curve {'/'.join(map(str, keys))} {'/'.join(f'{vc[k]:.2f}' for k in keys)}\n"]
    tgt = style(generate(N, ctl, sk, sc, ratio, Bt, Gm, S, 99, dials=dials, tau=2, **hab))[0]
    grid = {t: style(generate(N, toks, sk, sc, ratio, Bt, Gm, S, 5, dials=dials, tau=t, **hab))[0] for t in TAUS}
    rec = min(TAUS, key=lambda t: abs(grid[t] - tgt)); fit = min(TAUS, key=lambda t: abs(grid[t] - vS))
    out.append(f"- Control: English target tau 2 (style {tgt:.2f}) recovered as {rec} -> {'PASS' if abs(TAUS.index(rec) - TAUS.index(2)) <= 1 else 'FAIL'}")
    out.append(f"- Grid (page style): {'; '.join(f'tau {t}: {grid[t]:.2f}' for t in TAUS)} -> fit tau {fit}\n")
    print("\n".join(out), file=sys.stderr, flush=True)
    out.append("| Model | Misses per seed (of 18) | Mean | Page style per seed | Within 25% | Curve 24/96/240 | Curve within 0.05 | Top 3 varying (seed 7) | Most often missed |\n|---|---|---:|---|---:|---|---:|---|---|")
    for name, t in (("Smooth window (T250)", 0), (f"Drifting dials, tau {fit}", fit)):
        per, ps, cs, often, top = [], [], [], Counter(), None
        for seed in range(7, 12):
            T = generate(N, toks, sk, sc, ratio, Bt, Gm, S, seed, dials=dials, tau=t, **hab); _, m = score(T, tv, dv); s_, rk, o = style(T); c = cv(T)
            per.append(len(m)); ps.append(s_); cs.append(c); often.update(m)
            if top is None: top = ", ".join(f"{k} {o[k]:.1f}" for k in rk[:3])
        hit = sum(all(k in c and abs(c[k] - vc[k]) <= .05 for k in keys) for c in cs)
        out.append(f"| {name} | {', '.join(map(str, per))} | {statistics.mean(per):.1f} | {', '.join(f'{x:.2f}' for x in ps)} | {sum(near(x, vS) for x in ps)}/5 | "
                   + "/".join(f"{statistics.mean(c[k] for c in cs if k in c):.2f}" for k in keys) + f" | {hit}/5 | {top} | {', '.join(f'{k} ({v}/5)' for k, v in often.most_common(5)) or '-'} |")
        print(out[-1], file=sys.stderr, flush=True)
    print("\n".join(out) + "\n")
