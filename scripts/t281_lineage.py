"""T281: lineage code over the T250 model (each form's spelling copied from its last use, S79 edits with drifting habits), layout B.
Usage: t281_lineage.py REPO BIBLES WORK DL"""
import json, math, random, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len, traits  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t229_period import dist  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t250_layout import setup, score, generate  # noqa: E402
from t254_page_offset import HABITS, flat_pages, near  # noqa: E402
from t255_e_habit import over_all  # noqa: E402
from t277_memory2scale import measure, obj  # noqa: E402

MUS = (.02, .05, .1, .2)
SS = (.5, 1, 2)
TCS = (126, 3200)
KEY = (24, 384, 6144)
EDITS = None

def edit(w, th, rnd):
    s = "^" + w + "$"; opts = []
    for k, (a, b) in enumerate(EDITS):
        for i in range(len(s)):
            if s.startswith(a, i):
                n = (s[:i] + b + s[i + len(a):]).replace("^", "").replace("$", "")
                if 1 <= len(n) <= 12 and n != w: opts.append((k, n))
    if not opts: return w
    return rnd.choices([n for _, n in opts], [math.exp(th[k]) for k, _ in opts])[0]

def layer(T, mu, s, seed):
    rnd = random.Random(seed); th = [[rnd.gauss(0, s) for _ in TCS] for _ in EDITS]; cur, lin, out = {}, defaultdict(set), []
    for pg in T:
        npg = []
        for para in pg:
            npara = []
            for ln in para:
                nl = []
                for w in ln:
                    w0 = "".join(w); x = cur.get(w0, w0)
                    if rnd.random() < mu: x = edit(x, [sum(c) for c in th], rnd)
                    cur[w0] = x; lin[x].add(w0); nl.append(tuple(vx.glyphs(x)))
                    th = [[v - v / tc + rnd.gauss(0, s * math.sqrt(2 / tc)) for v, tc in zip(c, TCS)] for c in th]
                npara.append(nl)
            npg.append(npara)
        out.append(npg)
    flat = ["".join(w) for pg in out for p in pg for l in p for w in l]
    return out, sum(len(lin[x]) > 1 for x in flat) / len(flat)

def share2(T): o = over_all(flat_pages(T))[2]; return sum(v > 2 for v in o.values()) / len(o)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), "B"; rd = Path(sys.argv[3]).parent / "results"
    sys.path.insert(0, str(repo.resolve() / "research/2026-12-19-fabrication")); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1  # noqa: E402
    sys.argv = argv; EDITS = F1.RETOUCHES
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    tv, dv = traits(V), dist(V); toks = setup(N, V, "German", bib, dl, L); ctl = setup(N, V, "English", bib, dl, L)
    T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    vc, vs = measure(V)
    tgt = measure(layer(generate(N, ctl, sk, sc, ratio, Bt, Gm, S, 99, **hab)[0], .05, 1, 99)[0]); base5 = generate(N, toks, sk, sc, ratio, Bt, Gm, S, 5, **hab)[0]
    grid = {(m, s): measure(layer(base5, m, s, 5)[0]) for m in MUS for s in SS}; print("grid done", file=sys.stderr, flush=True)
    rec = min(grid, key=lambda g: obj(*grid[g], *tgt)); fit = min(grid, key=lambda g: obj(*grid[g], vc, vs))
    okc = abs(MUS.index(rec[0]) - 1) <= 1 and abs(SS.index(rec[1]) - 1) <= 1
    out = [f"### Layout B: Voynich D 24/384/6144 {'/'.join(f'{vc[k]:.2f}' for k in KEY)}, page style {vs:.2f}, features > 2 {share2(V):.0%}\n",
           f"- Control: English target (mu .05, s 1) recovered as mu {rec[0]}, s {rec[1]} -> {'PASS' if okc else 'FAIL'}", f"- Fit: mu {fit[0]}, s {fit[1]}\n",
           "| mu \\ s | " + " | ".join(str(s) for s in SS) + " |\n|---|" + "---|" * len(SS)]
    for m in MUS: out.append(f"| {m} | " + " | ".join(f"{'/'.join(f'{grid[(m, s)][0][k]:.2f}' for k in KEY)}, style {grid[(m, s)][1]:.2f}" for s in SS) + " |")
    out.append("\n| Model | Misses per seed (of 18) | Mean | Page style per seed | Within 25% | Features > 2 (seed 7) | D 24/384/6144 | Curve within 0.07 | Forms shared by 2+ lineages | Most often missed |\n|---|---|---:|---|---:|---:|---|---:|---:|---|")
    for name, kw in (("T250 model", None), (f"Lineage code, mu {fit[0]}, s {fit[1]}", fit)):
        per, ps, cs, often, amb, b2 = [], [], [], Counter(), None, None
        for seed in range(7, 12):
            T, _ = generate(N, toks, sk, sc, ratio, Bt, Gm, S, seed, **hab); a = 0.0
            if kw: T, a = layer(T, kw[0], kw[1], seed)
            _, m = score(T, tv, dv); c, s_ = measure(T); per.append(len(m)); ps.append(s_); cs.append(c); often.update(m)
            if amb is None: amb, b2 = a, share2(T)
        hit = sum(all(abs(c[k] - vc[k]) <= .07 for k in KEY) for c in cs)
        out.append(f"| {name} | {', '.join(map(str, per))} | {statistics.mean(per):.1f} | {', '.join(f'{x:.2f}' for x in ps)} | {sum(near(x, vs) for x in ps)}/5 | {b2:.0%} | "
                   + "/".join(f"{statistics.mean(c[k] for c in cs):.2f}" for k in KEY) + f" | {hit}/5 | {amb:.1%} | {', '.join(f'{k} ({v}/5)' for k, v in often.most_common(6)) or '-'} |")
        print(out[-1], file=sys.stderr, flush=True)
    print("\n".join(out) + "\n")
