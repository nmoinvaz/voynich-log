"""T255: per-page e-count habit (E) and a window offset that jitters around book progress (P).
Usage: t255_e_habit.py REPO BIBLES WORK DL LAYOUT"""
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
from t253_pages import features, disp, permute, kw_excess  # noqa: E402
from t254_page_offset import HABITS, flat_pages, near  # noqa: E402

TAUS = (0, .25, .5, .75, 1, 1.5)
SIGMAS = (.5, .75, 1, 1.5, 2)

def generate(N, toks, sk, scale, ratio, beta, gamma, sigma, seed, delta=1, lam=1, phi=1, tau=0, jitter=0):
    rnd = random.Random(seed); prnd = random.Random(seed + 1000); T, i, used, cache = [], 0, [], {}
    total = min(sum(n for pg in sk for n, _ in pg), len(toks))

    def choose(tok, cur, c, first_line, prev_open, room, eps):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        opts, ws = cache[tok], []
        for w, ts in opts:
            v = eps ** w.count("e")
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
        npg = sum(n for n, _ in pg_sk)
        if i + npg > len(toks): break
        pg, prev_open = [], None; eps = math.exp(prnd.gauss(0, tau)) if tau else 1.0; jit = prnd.gauss(0, jitter) if jitter else 0.0
        for n, wd in pg_sk:
            lines, cur, cl = [], [], 0; width = wd * scale
            for tok in toks[i:i + n]:
                c = 5 * len(used) / total + jit; y = choose(tok, cur, c, not lines, prev_open if not cur else None, width - cl, eps)
                if cur and cl + len(y) > width:
                    lines.append(cur); prev_open = cur[0][0]; cur, cl = [], 0; y = choose(tok, cur, c, False, prev_open, width, eps)
                cur.append(y); cl += len(y); used.append(tok)
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        T.append(pg)
    return T, used

def over_all(pages, reps=20):
    F = features([w for p in pages for w in p]); g = ["x"] * len(pages); rnd = random.Random(1); nl = [permute(pages, g, rnd) for _ in range(reps)]
    o = {k: disp(pages, g, f) / (sum(disp(q, g, f) for q in nl) / reps) for k, f in F.items()}
    rank = sorted(o, key=o.get, reverse=True); return statistics.median(o.values()), rank, o

def style(T): return over_all(flat_pages(T))[0]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; B, G, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    tv, dv = traits(V), dist(V); toks = setup(N, V, "German", bib, dl, L); ctl = setup(N, V, "English", bib, dl, L)
    T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    vp = flat_pages(V); vs, vr, vo = over_all(vp); vk = kw_excess(vp, ["x"] * len(vp))[2]
    out = [f"### Layout {L}: Voynich page style {vs:.2f}, glyph e {vo['glyph e']:.1f} (rank {vr.index('glyph e') + 1}), page keywords {vk:.2f}x\n"]
    fits = {}
    for var, grid, known, kw in (("E", TAUS, .5, lambda v: dict(sigma=S, tau=v)), ("P", SIGMAS, 1, lambda v: dict(sigma=v, jitter=1))):
        tgt = style(generate(N, ctl, sk, sc, ratio, B, G, seed=99, **hab, **kw(known))[0])
        cr = {v: style(generate(N, toks, sk, sc, ratio, B, G, seed=5, **hab, **kw(v))[0]) for v in grid}
        rec = min(grid, key=lambda v: abs(cr[v] - tgt)); fits[var] = min(grid, key=lambda v: abs(cr[v] - vs))
        out.append(f"- Variant {var}: control target {known} (style {tgt:.2f}) recovered as {rec} -> {'PASS' if abs(grid.index(rec) - grid.index(known)) <= 1 else 'FAIL'}; "
                   f"grid {'; '.join(f'{v}: {cr[v]:.2f}' for v in grid)}; fit {fits[var]}")
        print(out[-1], file=sys.stderr, flush=True)
    out.append("\n| Model | Misses per seed (of 18) | Mean | Page style per seed | Within 25% | Glyph e (rank), seed 7 | Top 3 features, seed 7 | Page keywords | Most often missed |\n|---|---|---:|---|---:|---|---|---:|---|")
    for name, kw in ((f"Smooth window (T250)", dict(sigma=S)), (f"E: e habit, tau {fits['E']}", dict(sigma=S, tau=fits["E"])),
                     (f"P: offset around progress, sigma {fits['P']}", dict(sigma=fits["P"], jitter=1))):
        per, ps, ks, often, top = [], [], [], Counter(), None
        for seed in range(7, 12):
            T, _ = generate(N, toks, sk, sc, ratio, B, G, seed=seed, **hab, **kw); r, m = score(T, tv, dv); fp = flat_pages(T)
            s_, rk, o = over_all(fp); per.append(len(m)); ps.append(s_); ks.append(kw_excess(fp, ["x"] * len(fp))[2]); often.update(m)
            if top is None: top = (f"{o.get('glyph e', float('nan')):.1f} ({rk.index('glyph e') + 1 if 'glyph e' in rk else '-'})", ", ".join(f"{k} {o[k]:.1f}" for k in rk[:3]))
        out.append(f"| {name} | {', '.join(map(str, per))} | {statistics.mean(per):.1f} | {', '.join(f'{x:.2f}' for x in ps)} | {sum(near(x, vs) for x in ps)}/5 | "
                   f"{top[0]} | {top[1]} | {statistics.mean(ks):.2f} {'✓' if near(statistics.mean(ks), vk) else '✗'} | {', '.join(f'{k} ({v}/5)' for k, v in often.most_common(5)) or '-'} |")
        print(out[-1], file=sys.stderr, flush=True)
    out.insert(1, f"Voynich top 3: {', '.join(f'{k} {vo[k]:.1f}' for k in vr[:3])}\n")
    print("\n".join(out) + "\n")
