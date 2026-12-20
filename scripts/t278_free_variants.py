"""T278: free-variant layer (drifting e-run, i-run, a/o habits inside words) over the T250 model, layout B.
Usage: t278_free_variants.py REPO BIBLES WORK DL"""
import json, math, random, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len, traits  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t229_period import dist  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t250_layout import setup, score, generate  # noqa: E402
from t254_page_offset import HABITS, flat_pages, near  # noqa: E402
from t255_e_habit import over_all  # noqa: E402
from t268_crosspage import page_streams  # noqa: E402
from t275_scalefree import dcurve  # noqa: E402

RS = (.1, .25, .5)
SS = (.5, 1, 2)
TCS = (126, 3200)
KEY = (24, 384, 6144)

def lg(x): return 1 / (1 + math.exp(-x))

def runs(w, g):
    out, k = [], 0
    while k < len(w):
        if w[k] == g:
            j = k
            while j < len(w) and w[j] == g: j += 1
            out.append((k, j)); k = j
        else: k += 1
    return out

def rewrite_word(w, th, r, rnd):
    if len(w) < 3: return w
    w = list(w)
    for gi, g in enumerate(("e", "i")):
        for a, b in reversed(runs(w, g)):
            if a == 0 or b == len(w) or rnd.random() >= r: continue
            if rnd.random() < lg(th[gi]): w.insert(b, g)
            elif b - a > 1: del w[a]
    for k in range(1, len(w) - 1):
        if w[k] in ("a", "o") and rnd.random() < r:
            p_a = lg(th[2]); w[k] = "a" if rnd.random() < p_a else "o"
    return tuple(w)

def layer(T, r, s, seed):
    rnd = random.Random(seed); th = [[rnd.gauss(0, s) for _ in TCS] for _ in range(3)]; out = []
    for pg in T:
        npg = []
        for para in pg:
            npara = []
            for ln in para:
                nl = []
                for w in ln:
                    nl.append(rewrite_word(w, [sum(x) for x in th], r, rnd))
                    th = [[x - x / tc + rnd.gauss(0, s * math.sqrt(2 / tc)) for x, tc in zip(comp, TCS)] for comp in th]
                npara.append(nl)
            npg.append(npara)
        out.append(npg)
    return out

def norm(w):
    out = []
    for g in w:
        g = "a" if g == "o" else g
        if out and g in ("e", "i") and out[-1] == g: continue
        out.append(g)
    return tuple(out)

def measure(T): return {s: v[0] for s, v in dcurve([w for p in page_streams(T) for w in p]).items()}, over_all(flat_pages(T))[0]

def obj(c, s, vc, vs): return sum((c[k] - vc[k]) ** 2 for k in vc if k in c) + ((s - vs) / vs) ** 2

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), "B"; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    tv, dv = traits(V), dist(V); toks = setup(N, V, "German", bib, dl, L); ctl = setup(N, V, "English", bib, dl, L)
    T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    vc, vs = measure(V)
    tgt = measure(layer(generate(N, ctl, sk, sc, ratio, Bt, Gm, S, 99, **hab)[0], .25, 1, 99)); base5 = generate(N, toks, sk, sc, ratio, Bt, Gm, S, 5, **hab)[0]
    grid = {(r, s): measure(layer(base5, r, s, 5)) for r in RS for s in SS}; print("grid done", file=sys.stderr, flush=True)
    rec = min(grid, key=lambda g: obj(*grid[g], *tgt)); fit = min(grid, key=lambda g: obj(*grid[g], vc, vs))
    okc = abs(RS.index(rec[0]) - 1) <= 1 and abs(SS.index(rec[1]) - 1) <= 1 and rec != (RS[0], SS[0]) and rec != (RS[2], SS[2])
    out = [f"### Layout B: Voynich D 24/384/6144 {'/'.join(f'{vc[k]:.2f}' for k in KEY)}, page style {vs:.2f}\n",
           f"- Control: English target (r .25, s 1) recovered as r {rec[0]}, s {rec[1]} -> {'PASS' if okc else 'FAIL'}", f"- Fit: r {fit[0]}, s {fit[1]}\n",
           "| r \\ s | " + " | ".join(str(s) for s in SS) + " |\n|---|" + "---|" * len(SS)]
    for r in RS: out.append(f"| {r} | " + " | ".join(f"{'/'.join(f'{grid[(r, s)][0][k]:.2f}' for k in KEY)}, style {grid[(r, s)][1]:.2f}" for s in SS) + " |")
    out.append("\n| Model | Misses per seed (of 18) | Mean | Page style per seed | Within 25% | D 24/384/6144 | Curve within 0.07 | Unique decode after normalizing | Most often missed |\n|---|---|---:|---|---:|---|---:|---:|---|")
    for name, kw in (("T250 model", None), (f"Free-variant layer, r {fit[0]}, s {fit[1]}", fit)):
        per, ps, cs, often, uq = [], [], [], Counter(), None
        for seed in range(7, 12):
            T, used = generate(N, toks, sk, sc, ratio, Bt, Gm, S, seed, **hab); Tl = layer(T, kw[0], kw[1], seed) if kw else T
            _, m = score(Tl, tv, dv); c, s_ = measure(Tl); per.append(len(m)); ps.append(s_); cs.append(c); often.update(m)
            if uq is None:
                flat = [w for pg in Tl for p in pg for l in p for w in l]; meaning = defaultdict(set)
                for w, t in zip(flat, used): meaning[norm(w)].add(t)
                uq = sum(len(meaning[norm(w)]) == 1 for w in flat) / len(flat)
        hit = sum(all(abs(c[k] - vc[k]) <= .07 for k in KEY) for c in cs)
        out.append(f"| {name} | {', '.join(map(str, per))} | {statistics.mean(per):.1f} | {', '.join(f'{x:.2f}' for x in ps)} | {sum(near(x, vs) for x in ps)}/5 | "
                   + "/".join(f"{statistics.mean(c[k] for c in cs):.2f}" for k in KEY) + f" | {hit}/5 | {uq:.1%} | {', '.join(f'{k} ({v}/5)' for k, v in often.most_common(6)) or '-'} |")
        print(out[-1], file=sys.stderr, flush=True)
    print("\n".join(out) + "\n")
