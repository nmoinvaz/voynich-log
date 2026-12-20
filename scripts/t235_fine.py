"""T235: finer tuning of the window hybrid; which misses are tuning and which are structure.
Usage: t235_fine.py REPO BIBLES WORK DL"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import CORE, structure, skeleton, words, mean_len, traits, match, fmt, LABEL  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t229_period import dist, dmatch  # noqa: E402
from t231_naibbe_hybrid import Naibbe, clean, respace, generate as gen231  # noqa: E402
from t234_window_hybrid import generate  # noqa: E402

BETAS, GAMMAS, SIGMAS = (1, 1.5, 2), (0, .5, 1, 1.5, 2), (2, 3)
GRID = [(b, g, s) for b in BETAS for g in GAMMAS for s in SIGMAS]
DK = ["glyphs", "h1", "h2", "len", "sd"]; TUNED = ("edge", "near", "drift")
DL = {"glyphs": "Glyph types (>= 0.1%)", "h1": "h1 (bits)", "h2": "h2, conditional (bits)", "len": "Mean word length", "sd": "SD of word length"}

def score(T):
    return traits(T, layout=False), dist(T)

def misses(r, q, tv, dv):
    m = {k for k in CORE if not match(k, r[k], tv[k])} | {k for k in DK if not dmatch(k, q[k], dv[k])}
    return m

def obj(r, t):
    return sum(abs(r[k] - t[k]) / abs(t[k]) for k in ("edge", "near")) + abs(r["drift"][0] - t["drift"][0]) / abs(t["drift"][0])

def sweep(N, toks, sk, sc, ratio, t, seed):
    out = []
    for b, g, s in GRID:
        T, _ = generate(N, toks, sk, sc, ratio, b, g, s, seed); r, q = score(T); out.append(((b, g, s), r, q, obj(r, t)))
    return out

def step(v, grid, want): return abs(grid.index(v) - grid.index(want))

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]), Path(sys.argv[4]); V = {L: structure(L) for L in "AB"}
    N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    letters = clean(" ".join(pliny(dl, set(range(20, 28))))); toks = respace(letters, random.Random(20261218))
    nB, nA = len(words(V["B"])), len(words(V["A"])); STREAM = {"B": toks[:nB + 3000], "A": toks[nB + 3000:nB + nA + 6000], "C": toks[nB + nA + 6000:2 * nB + nA + 9000]}
    tv = {L: traits(V[L], layout=False) for L in "AB"}; dv = {L: dist(V[L]) for L in "AB"}; ratio = {L: edge_ratio(V[L]) for L in "AB"}
    T0, _ = gen231(N, STREAM["B"], skeleton(V["B"]), 1.0, ratio["B"], 0, 0, 1)
    sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V["B"]))
    print("## T235: window hybrid on a finer grid\n")
    skB = skeleton(V["B"]); Tk, _ = generate(N, STREAM["C"], skB, sc, ratio["B"], 1.5, 1, 3, 99); tk, _ = score(Tk)
    best = min(sweep(N, STREAM["B"], skB, sc, ratio["B"], tk, 5), key=lambda x: x[3])[0]
    ok = step(best[0], BETAS, 1.5) <= 1 and step(best[1], GAMMAS, 1) <= 1 and step(best[2], SIGMAS, 3) <= 1
    print(f"Control, known beta 1.5 gamma 1 sigma 3 recovered as beta {best[0]:g} gamma {best[1]:g} sigma {best[2]:g}: {'PASS' if ok else 'FAIL'}\n", flush=True)
    for L in "AB":
        sk = skeleton(V[L]); res = sweep(N, STREAM[L], sk, sc, ratio[L], tv[L], 5); (b, g, s), *_ = min(res, key=lambda x: x[3])
        always = set(CORE) | set(DK)
        for _, r, q, _ in res: always &= misses(r, q, tv[L], dv[L])
        fewest = min(len(misses(r, q, tv[L], dv[L])) for _, r, q, _ in res)
        T, used = generate(N, STREAM[L], sk, sc, ratio[L], b, g, s, 7); r, q = score(T)
        dec = [N.decode(w) for pg in T for p in pg for l in p for w in l] == used
        m = misses(r, q, tv[L], dv[L]); unt = m - set(TUNED); tuned_ok = not (m & set(TUNED))
        print(f"### Layout {L}: tuned beta {b:g}, gamma {g:g}, sigma {s:g}; decodes exactly: {'PASS' if dec else 'FAIL'}\n")
        print(f"| Trait | Voynich {L} | Tuned window hybrid (fresh seed) | Missed at all 30 grid points |\n|---|---:|---:|---|")
        for k in DK:
            f = (lambda v: f"{v:.0f}") if k == "glyphs" else (lambda v: f"{v:.2f}")
            print(f"| {DL[k]} | {f(dv[L][k])} | {f(q[k])} {'✗' if k in m else '✓'} | {'structural' if k in always else ''} |")
        for k in CORE:
            tag = " (tuned)" if k in TUNED else ""
            print(f"| {LABEL[k]}{tag} | {fmt(k, tv[L][k])} | {fmt(k, r[k])} {'✗' if k in m else '✓'} | {'structural' if k in always else ''} |")
        print(f"\nTuned traits all match: {tuned_ok}; untuned misses {len(unt)} of 11 ({', '.join(sorted(unt)) or 'none'}); "
              f"fewest misses at any grid point: {fewest} of 14\n", flush=True)
