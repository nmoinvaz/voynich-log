"""T277: two-scale spelling memory (last 40 and last 3,000 words) on the T250 model, layout B; Timm curve as reference.
Usage: t277_memory2scale.py REPO BIBLES WORK DL"""
import json, math, random, statistics, sys
from collections import Counter, deque
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len, traits  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t229_period import dist  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, one_edit  # noqa: E402
from t234_window_hybrid import table_opts, ORDER  # noqa: E402
from t250_layout import setup, score  # noqa: E402
from t254_page_offset import HABITS, flat_pages, near  # noqa: E402
from t255_e_habit import over_all  # noqa: E402
from t268_crosspage import page_streams  # noqa: E402
from t275_scalefree import dcurve, SEPS  # noqa: E402

K1S = (0, 10, 30, 100)
K2S = (0, 3, 10, 30)
M1, M2 = 40, 3000
KEY = (24, 384, 6144)

def generate(N, toks, sk, scale, ratio, beta, gamma, sigma, seed, delta=1, lam=1, phi=1, k1=0.0, k2=0.0):
    rnd = random.Random(seed); T, i, used, cache = [], 0, [], {}; total = min(sum(n for pg in sk for n, _ in pg), len(toks))
    mems = [(deque(), Counter(), M1), (deque(), Counter(), M2)]

    def choose(tok, cur, c, first_line, prev_open, room):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        opts, ws = cache[tok], []
        for w, ts in opts:
            v = 1.0
            for t in ts: v *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * sigma ** 2))
            if k1 and mems[0][1][w]: v *= 1 + k1
            if k2 and mems[1][1][w]: v *= 1 + k2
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
                for dq, cn, m in mems:
                    dq.append(y); cn[y] += 1
                    if len(dq) > m: cn[dq.popleft()] -= 1
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        T.append(pg)
    return T, used

def measure(T): return {s: v[0] for s, v in dcurve([w for p in page_streams(T) for w in p]).items()}, over_all(flat_pages(T))[0]

def obj(c, s, vc, vs): return sum((c[k] - vc[k]) ** 2 for k in vc if k in c) + ((s - vs) / vs) ** 2

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), "B"; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    tv, dv = traits(V), dist(V); toks = setup(N, V, "German", bib, dl, L); ctl = setup(N, V, "English", bib, dl, L)
    T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    vc, vs = measure(V)
    tm = [tuple(vx.glyphs(w)) for w in vx.timm()]; tcv = {s: v[0] for s, v in dcurve(tm[:len(words(V))]).items()}
    tc_, ts_ = measure(generate(N, ctl, sk, sc, ratio, Bt, Gm, S, 99, k1=30, k2=10, **hab)[0])
    grid = {(a, b): measure(generate(N, toks, sk, sc, ratio, Bt, Gm, S, 5, k1=a, k2=b, **hab)[0]) for a in K1S for b in K2S}
    print("grid done", file=sys.stderr, flush=True)
    rec = min(grid, key=lambda g: obj(*grid[g], tc_, ts_)); fit = min(grid, key=lambda g: obj(*grid[g], vc, vs))
    okc = abs(K1S.index(rec[0]) - 2) <= 1 and abs(K2S.index(rec[1]) - 2) <= 1
    out = [f"### Layout B: Voynich D at {'/'.join(map(str, KEY))} words {'/'.join(f'{vc[k]:.2f}' for k in KEY)}, page style {vs:.2f}; Timm {'/'.join(f'{tcv[k]:.2f}' for k in KEY if k in tcv)}\n",
           f"- Control: English target (k1 30, k2 10) recovered as k1 {rec[0]}, k2 {rec[1]} -> {'PASS' if okc else 'FAIL'}", f"- Fit: k1 {fit[0]}, k2 {fit[1]}\n",
           "| k1 \\ k2 | " + " | ".join(str(b) for b in K2S) + " |\n|---|" + "---|" * len(K2S)]
    for a in K1S: out.append(f"| {a} | " + " | ".join(f"{'/'.join(f'{grid[(a, b)][0][k]:.2f}' for k in KEY)}, style {grid[(a, b)][1]:.2f}" for b in K2S) + " |")
    out.append("\n| Model | Misses per seed (of 18) | Mean | Page style per seed | Within 25% | D 24/384/6144 | Curve within 0.07 | Decodes (seed 7) | Most often missed |\n|---|---|---:|---|---:|---|---:|---|---|")
    for name, kw in (("T250 model", {}), (f"Two-scale memory, k1 {fit[0]}, k2 {fit[1]}", dict(k1=fit[0], k2=fit[1]))):
        per, ps, cs, often, dec = [], [], [], Counter(), None
        for seed in range(7, 12):
            T, used = generate(N, toks, sk, sc, ratio, Bt, Gm, S, seed, **kw, **hab); _, m = score(T, tv, dv); c, s_ = measure(T)
            per.append(len(m)); ps.append(s_); cs.append(c); often.update(m)
            if dec is None: flat = [w for pg in T for p in pg for l in p for w in l]; dec = sum(N.decode(w) == t for w, t in zip(flat, used)) / len(flat)
        hit = sum(all(abs(c[k] - vc[k]) <= .07 for k in KEY) for c in cs)
        out.append(f"| {name} | {', '.join(map(str, per))} | {statistics.mean(per):.1f} | {', '.join(f'{x:.2f}' for x in ps)} | {sum(near(x, vs) for x in ps)}/5 | "
                   + "/".join(f"{statistics.mean(c[k] for c in cs):.2f}" for k in KEY) + f" | {hit}/5 | {dec:.1%} | {', '.join(f'{k} ({v}/5)' for k, v in often.most_common(5)) or '-'} |")
        print(out[-1], file=sys.stderr, flush=True)
    out.append("\nTimm full curve: " + ", ".join(f"{s}: {tcv[s]:.2f}" for s in SEPS if s in tcv))
    print("\n".join(out) + "\n")
