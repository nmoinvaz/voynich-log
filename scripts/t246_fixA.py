"""T246: fix Voynich A's misses with a lower letter-pairing rate or a short-spelling habit (German window hybrid).
Usage: t246_fixA.py REPO BIBLES WORK DL {control|fit}"""
import math, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len, traits  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t229_period import dist  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, one_edit  # noqa: E402
from t234_window_hybrid import table_opts, ORDER  # noqa: E402
from t241_contest import plain_words, misses  # noqa: E402

RHOS, LAMS, GAMMAS = (17, 21, 25, 29), (1, .85, .7, .55), (.5, 1, 1.5)
BETA, SIGMA = 1.5, 3

def units(ws, rho, rnd):
    s = "".join(ws); out, i = [], 0
    while i < len(s):
        if i == len(s) - 1 or rnd.random() < rho / 36: out.append(s[i]); i += 1
        else: out.append(s[i:i + 2]); i += 2
    return out

def generate(N, toks, sk, scale, ratio, gamma, lam, seed):
    rnd = random.Random(seed); T, i, used, cache = [], 0, [], {}; total = min(sum(n for pg in sk for n, _ in pg), len(toks))

    def choose(tok, cur, c):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        opts, ws = cache[tok], []
        for w, ts in opts:
            v = lam ** len(w)
            for t in ts: v *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * SIGMA ** 2))
            if cur:
                v *= ratio(cur[-1][-1], w[0]) ** BETA
                if gamma and any(one_edit(w, p) for p in cur[-3:]): v *= 1 + gamma
            ws.append(v)
        return rnd.choices(opts, ws)[0][0]

    for pg_sk in sk:
        if i + sum(n for n, _ in pg_sk) > len(toks): break
        pg = []
        for n, wd in pg_sk:
            lines, cur, cl = [], [], 0
            for tok in toks[i:i + n]:
                c = 5 * len(used) / total; y = choose(tok, cur, c)
                if cur and cl + len(y) > wd * scale: lines.append(cur); cur, cl = [], 0; y = choose(tok, cur, c)
                cur.append(y); cl += len(y); used.append(tok)
            lines.append(cur); pg.append(lines); i += n
        T.append(pg)
    return T, used

def objective(r, q, t, tq):
    return (sum(abs(r[k] - t[k]) / abs(t[k]) for k in ("edge", "near")) + abs(r["drift"][0] - t["drift"][0]) / abs(t["drift"][0])
            + abs(q["len"] - tq["len"]) / tq["len"])

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, part = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]
    V = structure("A"); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    ws = plain_words("German", bib, dl); half = len(ws) // 2; fit_ws, ctl_ws = ws[half:], ws[:half]
    vl = mean_len(words(V)); tv = traits(V, layout=False); dv = dist(V)

    def scale_for(toks):
        T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 1, 1); return mean_len([w for pg in T0 for p in pg for l in p for w in l]) / vl

    def sweep(src, t, tq):
        res = []
        for rho in RHOS:
            toks = units(src, rho, random.Random(20261218)); sc = scale_for(toks)
            for lam in LAMS:
                for g in GAMMAS:
                    T, _ = generate(N, toks, sk, sc, ratio, g, lam, 5); r, q = traits(T, layout=False), dist(T); res.append((objective(r, q, t, tq), rho, lam, g))
        return min(res)

    if part == "control":
        toks = units(ctl_ws, 25, random.Random(7)); sc = scale_for(toks); Tk, _ = generate(N, toks, sk, sc, ratio, 1, .7, 99)
        _, rho, lam, g = sweep(fit_ws, traits(Tk, layout=False), dist(Tk))
        ok = abs(RHOS.index(rho) - 2) <= 1 and abs(LAMS.index(lam) - 2) <= 1 and abs(GAMMAS.index(g) - 1) <= 1
        print(f"Control: known rho 25/36, lambda 0.7, gamma 1 recovered as rho {rho}/36, lambda {lam}, gamma {g}: {'PASS' if ok else 'FAIL'}\n")
    else:
        d, rho, lam, g = sweep(fit_ws, tv, dv); print(f"### Fit on A: rho {rho}/36, lambda {lam}, gamma {g} (objective {d:.3f})\n")
        print("| Setting | Misses per seed (7-11) | Mean | Most often missed | Mean word length | Halves |\n|---|---|---:|---|---:|---:|")
        for name, (rr, ll, gg) in (("German baseline (rho 17, lambda 1, gamma 1)", (17, 1, 1)), (f"Fitted (rho {rho}, lambda {lam}, gamma {g})", (rho, lam, g))):
            toks = units(fit_ws, rr, random.Random(20261218)); sc = scale_for(toks); per, often, Ls, Hs = [], Counter(), [], []
            for seed in range(7, 12):
                T, used = generate(N, toks, sk, sc, ratio, gg, ll, seed); r, q = traits(T, layout=False), dist(T); m = misses(r, q, tv, dv)
                per.append(len(m)); often.update(m); Ls.append(q["len"]); Hs.append(r["halves"])
            print(f"| {name} | {', '.join(map(str, per))} | {statistics.mean(per):.1f} | {', '.join(f'{k} ({v}/5)' for k, v in often.most_common(4)) or 'none'} | "
                  f"{statistics.mean(Ls):.2f} (Voynich {dv['len']:.2f}) | {statistics.mean(Hs):.3f} (Voynich {tv['halves']:.3f}) |", flush=True)
        print()
