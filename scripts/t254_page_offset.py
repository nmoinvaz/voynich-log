"""T254: each page starts the sliding table window at its own offset.
Usage: t254_page_offset.py REPO BIBLES WORK DL LAYOUT"""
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
from t250_layout import setup, score, LAYOUT  # noqa: E402
from t253_pages import kw_excess  # noqa: E402
from t253_control import over  # noqa: E402

HABITS = {"A": dict(delta=.3, lam=1.15, phi=1), "B": dict(delta=.3, lam=1.3, phi=.05)}
SIGMAS = (.5, .75, 1, 1.5, 2, 3)
MODES = ("jump", "slide")

def generate(N, toks, sk, scale, ratio, beta, gamma, sigma, seed, delta=1, lam=1, phi=1, mode="smooth"):
    rnd = random.Random(seed); prnd = random.Random(seed + 1000); T, i, used, cache = [], 0, [], {}
    total = min(sum(n for pg in sk for n, _ in pg), len(toks))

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
        npg = sum(n for n, _ in pg_sk)
        if i + npg > len(toks): break
        pg, prev_open, u, k = [], None, prnd.uniform(0, 5), 0
        for n, wd in pg_sk:
            lines, cur, cl = [], [], 0; width = wd * scale
            for tok in toks[i:i + n]:
                c = 5 * len(used) / total if mode == "smooth" else u if mode == "jump" else u + k / npg
                y = choose(tok, cur, c, not lines, prev_open if not cur else None, width - cl)
                if cur and cl + len(y) > width:
                    lines.append(cur); prev_open = cur[0][0]; cur, cl = [], 0; y = choose(tok, cur, c, False, prev_open, width)
                cur.append(y); cl += len(y); used.append(tok); k += 1
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        T.append(pg)
    return T, used

def flat_pages(T): return [p for p in ([w for para in pg for ln in para for w in ln] for pg in T) if len(p) >= 30]

def page_style(T): return over(flat_pages(T))

def near(x, y): return abs(x - y) <= .25 * abs(y)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; B, G, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    tv, dv = traits(V), dist(V); toks = setup(N, V, "German", bib, dl, L); ctl = setup(N, V, "English", bib, dl, L)
    T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    vpages = flat_pages(V); vs = over(vpages); vk = kw_excess(vpages, ["x"] * len(vpages))[2]
    out = [f"### Layout {L}: Voynich page style {vs[0]:.2f} (most variable {vs[1]} {vs[2]:.1f}), page keywords {vk:.2f}x\n"]
    tgt = page_style(generate(N, ctl, sk, sc, ratio, B, G, 1, 99, mode="jump", **hab)[0])[0]
    grid = [(m, s) for m in MODES for s in SIGMAS]
    cr = {g: page_style(generate(N, toks, sk, sc, ratio, B, G, g[1], 5, mode=g[0], **hab)[0])[0] for g in grid}
    rec = min(grid, key=lambda g: abs(cr[g] - tgt)); ok = abs(SIGMAS.index(rec[1]) - SIGMAS.index(1)) <= 1
    fit = min(grid, key=lambda g: abs(cr[g] - vs[0]))
    out.append(f"- Control: English target (jump, sigma 1) page style {tgt:.2f}; recovered {rec[0]}, sigma {rec[1]} -> {'PASS' if ok else 'FAIL'}")
    out.append("- Fit grid (seed 5, page style): " + "; ".join(f"{m} {s}: {cr[(m, s)]:.2f}" for m, s in grid))
    out.append(f"- Fit to Voynich {vs[0]:.2f}: {fit[0]}, sigma {fit[1]}\n")
    print("\n".join(out), file=sys.stderr, flush=True)
    out.append("| Model | Misses per seed (of 18) | Mean | Page style per seed | Within 25% | Page keywords (mean) | Most variable feature (seed 7) | Most often missed |\n|---|---|---:|---|---:|---:|---|---|")
    for name, kw in ((f"Smooth window, sigma {S} (T250)", dict(mode="smooth", sigma=S)), (f"Page offset: {fit[0]}, sigma {fit[1]}", dict(mode=fit[0], sigma=fit[1]))):
        per, ps, ks, often, top = [], [], [], Counter(), None
        for seed in range(7, 12):
            T, _ = generate(N, toks, sk, sc, ratio, B, G, kw["sigma"], seed, mode=kw["mode"], **hab); r, m = score(T, tv, dv); fp = flat_pages(T)
            o = over(fp); per.append(len(m)); ps.append(o[0]); ks.append(kw_excess(fp, ["x"] * len(fp))[2]); often.update(m)
            if top is None: top = f"{o[1]} ({o[2]:.1f})"
        out.append(f"| {name} | {', '.join(map(str, per))} | {statistics.mean(per):.1f} | {', '.join(f'{x:.2f}' for x in ps)} | {sum(near(x, vs[0]) for x in ps)}/5 | "
                   f"{statistics.mean(ks):.2f} {'✓' if near(statistics.mean(ks), vk) else '✗'} | {top} | {', '.join(f'{k} ({v}/5)' for k, v in often.most_common(5)) or '-'} |")
        print(out[-1], file=sys.stderr, flush=True)
    print("\n".join(out) + "\n")
