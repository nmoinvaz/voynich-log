"""T264: how far must the spelling window move? Wandering window (pulled-back drift around the book trend) fitted to the within-page curve.
Usage: t264_window_wander.py REPO BIBLES WORK DL"""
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
from t254_page_offset import HABITS  # noqa: E402
from t255_e_habit import style  # noqa: E402
from t259_separation import streams, curve  # noqa: E402

TC = 118
SIGMAS = (.75, 1, 1.5, 2, 3)
AMPS = (.5, 1, 2, 3, 5)
KEY = (24, 96, 240)

def generate(N, toks, sk, scale, ratio, beta, gamma, sigma, seed, delta=1, lam=1, phi=1, amp=0.0, tc=TC):
    rnd = random.Random(seed); prnd = random.Random(seed + 1000); T, i, used, cache = [], 0, [], {}
    total = min(sum(n for pg in sk for n, _ in pg), len(toks)); x = prnd.gauss(0, amp) if amp else 0.0; path = []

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
                c = 5 * len(used) / total + x; y = choose(tok, cur, c, not lines, prev_open if not cur else None, width - cl)
                if cur and cl + len(y) > width:
                    lines.append(cur); prev_open = cur[0][0]; cur, cl = [], 0; y = choose(tok, cur, c, False, prev_open, width)
                cur.append(y); cl += len(y); used.append(tok); path.append(c)
                if amp: x += -x / tc + prnd.gauss(0, amp * math.sqrt(2 / tc))
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        T.append(pg)
    return T, path

def cv(T): return {s: v[0] for s, v in curve(streams(T))[0].items()}

def err(a, b): return sum((a[s] - b[s]) ** 2 for s in a if s in b)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), "B"; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    tv, dv = traits(V), dist(V); toks = setup(N, V, "German", bib, dl, L); ctl = setup(N, V, "English", bib, dl, L)
    T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    vc = cv(V); vS = style(V)
    tgt = cv(generate(N, ctl, sk, sc, ratio, Bt, Gm, 1.5, 99, amp=2, **hab)[0])
    grid = {(s, a): cv(generate(N, toks, sk, sc, ratio, Bt, Gm, s, 5, amp=a, **hab)[0]) for s in SIGMAS for a in AMPS}
    print("grid done", file=sys.stderr, flush=True)
    rec = min(grid, key=lambda g: err(grid[g], tgt)); fit = min(grid, key=lambda g: err(grid[g], vc))
    ok = abs(SIGMAS.index(rec[0]) - SIGMAS.index(1.5)) <= 1 and abs(AMPS.index(rec[1]) - AMPS.index(2)) <= 1
    out = [f"### Layout B: Voynich within-page curve D(24/96/240) {vc[24]:.2f}/{vc[96]:.2f}/{vc[240]:.2f}, page style {vS:.2f}\n",
           f"- Control: English target (sigma 1.5, drift SD 2) recovered as sigma {rec[0]}, drift SD {rec[1]} -> {'PASS' if ok else 'FAIL'}",
           f"- Fit to the Voynich curve: window width sigma {fit[0]}, drift SD {fit[1]} tables (time constant {TC} words)\n",
           "Grid, D at 24/96/240 words (seed 5):\n", "| sigma \\ drift SD | " + " | ".join(str(a) for a in AMPS) + " |\n|---|" + "---|" * len(AMPS)]
    for s in SIGMAS: out.append(f"| {s} | " + " | ".join(f"{grid[(s, a)][24]:.2f}/{grid[(s, a)][96]:.2f}/{grid[(s, a)][240]:.2f}" for a in AMPS) + " |")
    out.append("\n| Model | Misses per seed (of 18) | Mean | D 24/96/240 (mean) | Curve within 0.05 | Page style (mean) | Window move per 118 words | Most often missed |\n|---|---|---:|---|---:|---:|---:|---|")
    for name, s, a in (("Smooth window (T250)", S, 0), (f"Wandering window, sigma {fit[0]}, drift SD {fit[1]}", fit[0], fit[1])):
        per, curves, ps, often, mv = [], [], [], Counter(), []
        for seed in range(7, 12):
            T, path = generate(N, toks, sk, sc, ratio, Bt, Gm, s, seed, amp=a, **hab); _, m = score(T, tv, dv); c = cv(T)
            per.append(len(m)); curves.append(c); ps.append(style(T)); often.update(m); mv.append(statistics.mean(abs(path[k + TC] - path[k]) for k in range(0, len(path) - TC, 50)))
        hit = sum(all(abs(c[k] - vc[k]) <= .05 for k in KEY) for c in curves)
        out.append(f"| {name} | {', '.join(map(str, per))} | {statistics.mean(per):.1f} | " + "/".join(f"{statistics.mean(c[k] for c in curves):.2f}" for k in KEY)
                   + f" | {hit}/5 | {statistics.mean(ps):.2f} | {statistics.mean(mv):.2f} tables | {', '.join(f'{k} ({v}/5)' for k, v in often.most_common(5)) or '-'} |")
        print(out[-1], file=sys.stderr, flush=True)
    print("\n".join(out) + "\n")
