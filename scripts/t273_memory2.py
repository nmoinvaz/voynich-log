"""T273: spelling memory (extended grid) (favor spellings written in the last M words) on the T250 model, layout B.
Usage: t272_memory.py REPO BIBLES WORK DL"""
import json, math, random, statistics, sys
from collections import Counter, deque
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
from t270_axes import pages_of, signal_cov, shares  # noqa: E402

MS = (10, 20, 40, 80)
KAPPAS = (10, 30, 100, 300)
KEY = (24, 96, 240)

def generate(N, toks, sk, scale, ratio, beta, gamma, sigma, seed, delta=1, lam=1, phi=1, M=0, kappa=0.0):
    rnd = random.Random(seed); T, i, used, cache = [], 0, [], {}; total = min(sum(n for pg in sk for n, _ in pg), len(toks)); mem, cnt = deque(), Counter()

    def choose(tok, cur, c, first_line, prev_open, room):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        opts, ws = cache[tok], []
        for w, ts in opts:
            v = 1.0
            for t in ts: v *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * sigma ** 2))
            if M and cnt[w]: v *= 1 + kappa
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
                if M:
                    mem.append(y); cnt[y] += 1
                    if len(mem) > M: cnt[mem.popleft()] -= 1
            lines.append(cur); prev_open = cur[0][0] if cur else prev_open; pg.append(lines); i += n
        T.append(pg)
    return T, used

def cv(T): return {s: v[0] for s, v in curve(streams(T))[0].items()}

def style(T): return over_all(flat_pages(T))[0]

def obj(c, s, vc, vs): return sum((c[k] - vc[k]) ** 2 for k in vc if k in c) + ((s - vs) / vs) ** 2

def pc1(T):
    W = words(T); F = list(features(W).values()); sd = [statistics.pstdev([f(w) for w in W]) or 1 for f in F]; keep = [j for j, s in enumerate(sd) if s > 1e-9]
    return shares(signal_cov(pages_of(T), [F[j] for j in keep], [sd[j] for j in keep]))[0][0]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), "B"; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    tv, dv = traits(V), dist(V); toks = setup(N, V, "German", bib, dl, L); ctl = setup(N, V, "English", bib, dl, L)
    T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    vc, vs = cv(V), style(V)
    Tt, _ = generate(N, ctl, sk, sc, ratio, Bt, Gm, S, 99, M=40, kappa=30, **hab); tc_, ts_ = cv(Tt), style(Tt)
    grid = {}
    for m in MS:
        for k in KAPPAS:
            T, _ = generate(N, toks, sk, sc, ratio, Bt, Gm, S, 5, M=m, kappa=k, **hab); grid[(m, k)] = (cv(T), style(T))
    print("grid done", file=sys.stderr, flush=True)
    rec = min(grid, key=lambda g: obj(*grid[g], tc_, ts_)); fit = min(grid, key=lambda g: obj(*grid[g], vc, vs))
    ok = abs(MS.index(rec[0]) - 1) <= 1 and abs(KAPPAS.index(rec[1]) - 1) <= 1 and rec != (MS[0], KAPPAS[0]) or rec == (120, 3)
    out = [f"### Layout B: Voynich curve 24/96/240 {vc[24]:.2f}/{vc[96]:.2f}/{vc[240]:.2f}, page style {vs:.2f}\n",
           f"- Control: English target (M 40, kappa 30; curve {tc_[24]:.2f}/{tc_[96]:.2f}/{tc_[240]:.2f}, style {ts_:.2f}) recovered as M {rec[0]}, kappa {rec[1]} -> "
           f"{'PASS' if abs(MS.index(rec[0]) - 2) <= 1 and abs(KAPPAS.index(rec[1]) - 1) <= 1 else 'FAIL'}",
           f"- Fit: M {fit[0]}, kappa {fit[1]}\n", "| M \\ kappa | " + " | ".join(str(k) for k in KAPPAS) + " |\n|---|" + "---|" * len(KAPPAS)]
    for m in MS: out.append(f"| {m} | " + " | ".join(f"{grid[(m, k)][0][24]:.2f}/{grid[(m, k)][0][96]:.2f}/{grid[(m, k)][0][240]:.2f}, style {grid[(m, k)][1]:.2f}" for k in KAPPAS) + " |")
    out.append("\n| Model | Misses per seed (of 18) | Mean | Page style per seed | Within 25% | Curve 24/96/240 | Curve within 0.05 | PC1 (seed 7) | Decodes (seed 7) | Most often missed |\n|---|---|---:|---|---:|---|---:|---:|---|---|")
    for name, kw in (("T250 model", {}), (f"Spelling memory, M {fit[0]}, kappa {fit[1]}", dict(M=fit[0], kappa=fit[1]))):
        per, ps, cs, often, p1, dec = [], [], [], Counter(), None, None
        for seed in range(7, 12):
            T, used = generate(N, toks, sk, sc, ratio, Bt, Gm, S, seed, **kw, **hab); _, m = score(T, tv, dv); per.append(len(m)); ps.append(style(T)); cs.append(cv(T)); often.update(m)
            if p1 is None:
                p1 = pc1(T); flat = [w for pg in T for p in pg for l in p for w in l]; dec = sum(N.decode(w) == t for w, t in zip(flat, used)) / len(flat) if hasattr(N, "decode") else float("nan")
        hit = sum(all(abs(c[k] - vc[k]) <= .05 for k in KEY) for c in cs)
        out.append(f"| {name} | {', '.join(map(str, per))} | {statistics.mean(per):.1f} | {', '.join(f'{x:.2f}' for x in ps)} | {sum(near(x, vs) for x in ps)}/5 | "
                   + "/".join(f"{statistics.mean(c[k] for c in cs):.2f}" for k in KEY) + f" | {hit}/5 | {p1:.0%} | {dec:.1%} | {', '.join(f'{k} ({v}/5)' for k, v in often.most_common(5)) or '-'} |")
        print(out[-1], file=sys.stderr, flush=True)
    print("\n".join(out) + "\n")
