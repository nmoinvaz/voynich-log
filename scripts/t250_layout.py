"""T250: page-position scribe habits (line-start avoidance, first-line long spellings, fit at line end) on the best recreation.
Usage: t250_layout.py REPO BIBLES WORK DL LAYOUT"""
import json, math, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import CORE, structure, skeleton, words, mean_len, traits, match  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t229_period import dist, dmatch  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, one_edit  # noqa: E402
from t234_window_hybrid import table_opts, ORDER  # noqa: E402
from t241_contest import plain_words, Codebook, units  # noqa: E402
from t235_fine import DK  # noqa: E402

LAYOUT = ["linestart", "firstline", "shorten", "fill"]
GRID = {"delta": (1, .6, .3, .1), "lam": (1, 1.15, 1.3, 1.5), "phi": (1, .5, .2, .05)}
TRAIT = {"delta": "linestart", "lam": "firstline", "phi": "shorten"}

def generate(N, toks, sk, scale, ratio, beta, gamma, sigma, seed, delta=1, lam=1, phi=1):
    rnd = random.Random(seed); T, i, used, cache = [], 0, [], {}; total = min(sum(n for pg in sk for n, _ in pg), len(toks))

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
                c = 5 * len(used) / total; y = choose(tok, cur, c, not lines, prev_open if not cur else None, width - cl)
                if cur and cl + len(y) > width:
                    lines.append(cur); prev_open = cur[0][0]; cur, cl = [], 0; y = choose(tok, cur, c, False, prev_open, width)
                cur.append(y); cl += len(y); used.append(tok)
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        T.append(pg)
    return T, used

def setup(N, V, text, bib, dl, L):
    ws = plain_words(text, bib, dl); half = len(ws) // 2; part = ws[:half] if L == "B" else ws[half:]
    CB = Codebook(V, N, part, 0); toks = [t for _, t in units(part, CB.code, random.Random(20261218))]; return toks

def score(T, tv, dv):
    r, q = traits(T), dist(T); return r, {k for k in CORE + LAYOUT if not match(k, r[k], tv[k])} | {k for k in DK if not dmatch(k, q[k], dv[k])}

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; B, G, S = cfg["beta"], cfg["gamma"], cfg["sigma"]
    tv = traits(V); dv = dist(V); toks = setup(N, V, "German", bib, dl, L); ctl = setup(N, V, "English", bib, dl, L)
    T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    out = [f"### Layout {L} (German window hybrid, beta {B}, gamma {G}, sigma {S})\n"]
    best = {}
    for h, grid in GRID.items():
        k = TRAIT[h]
        Tk, _ = generate(N, ctl, sk, sc, ratio, B, G, S, 99, **{h: grid[2]}); target = traits(Tk)[k]
        rec = min(grid, key=lambda v: abs(traits(generate(N, toks, sk, sc, ratio, B, G, S, 5, **{h: v})[0])[k] - target))
        fit = [(abs(traits(generate(N, toks, sk, sc, ratio, B, G, S, 5, **{h: v})[0])[k] - tv[k]), v) for v in grid]; best[h] = min(fit)[1]
        out.append(f"- {h} for {k}: control target {grid[2]} recovered as {rec} ({'PASS' if abs(grid.index(rec) - 2) <= 1 else 'FAIL'}); "
                   f"fit to Voynich {tv[k]:+.3f}: {h} = {best[h]}")
        print(out[-1], file=sys.stderr, flush=True)
    configs = [("Baseline (no habits)", {})] + [(f"Only {h} = {best[h]}", {h: best[h]}) for h in GRID] + [("All three", dict(best))]
    out.append("\n| Model | Misses per seed (7-11, of 18) | Mean | Layout misses (mean, of 4) | " + " | ".join(LAYOUT) + " | Most often missed |\n|---|---|---:|---:|" + "---:|" * 4 + "---|")
    out.append(f"| Voynich {L} | - | - | - | " + " | ".join(f"{tv[k]:+.3f}" for k in LAYOUT) + " | - |")
    for name, kw in configs:
        per, lay, often, vals = [], [], Counter(), {k: [] for k in LAYOUT}
        for seed in range(7, 12):
            T, _ = generate(N, toks, sk, sc, ratio, B, G, S, seed, **kw); r, m = score(T, tv, dv)
            per.append(len(m)); lay.append(len(m & set(LAYOUT))); often.update(m)
            for k in LAYOUT: vals[k].append(r[k])
        out.append(f"| {name} | {', '.join(map(str, per))} | {statistics.mean(per):.1f} | {statistics.mean(lay):.1f} | "
                   + " | ".join(f"{statistics.mean(vals[k]):+.3f}" for k in LAYOUT) + f" | {', '.join(f'{k} ({v}/5)' for k, v in often.most_common(5))} |")
        print(out[-1], file=sys.stderr, flush=True)
    print("\n".join(out) + "\n")
