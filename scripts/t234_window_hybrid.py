"""T234: T231 Naibbe hybrid plus a window that slides across the six spelling tables as the scribe writes.
Usage: t234_window_hybrid.py REPO BIBLES WORK DL"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import CORE, structure, skeleton, words, mean_len, traits, match, fmt, LABEL  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t229_period import dist, dmatch  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, clean, respace, one_edit, generate as gen231  # noqa: E402
from t233_window import both  # noqa: E402

ORDER = list(CARDS)

def table_opts(N, tok):
    if len(tok) == 1: return [(N.g[("unigram", t, tok)], (ORDER.index(t),)) for t in ORDER]
    out = []
    for t1 in ORDER:
        for t2 in ORDER:
            w = N.g[("prefix", t1, tok[0])] + N.g[("suffix", t2, tok[1])]
            if w not in N.uni and N.cat[w] == {(tok[0], tok[1])}: out.append((w, (ORDER.index(t1), ORDER.index(t2))))
    return out or [(N.g[("prefix", "alpha", tok[0])] + N.g[("suffix", "alpha", tok[1])], (0, 0))]

def generate(N, toks, sk, scale, ratio, beta, gamma, sigma, seed):
    if sigma is None: return gen231(N, toks, sk, scale, ratio, beta, gamma, seed)
    rnd = random.Random(seed); T, i, used, cache = [], 0, [], {}
    total = sum(n for pg in sk for n, _ in pg); total = min(total, len(toks))

    def choose(tok, cur, c):
        if tok not in cache: cache[tok] = table_opts(N, tok)
        opts = cache[tok]; ws = []
        for w, ts in opts:
            x = 1.0
            for t in ts: x *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * sigma ** 2))
            if cur:
                x *= ratio(cur[-1][-1], w[0]) ** beta
                if gamma and any(one_edit(w, p) for p in cur[-3:]): x *= 1 + gamma
            ws.append(x)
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

SIGMAS = [0.5, 1, 2, None]
def sname(s): return "off" if s is None else f"{s:g}"

def pick(N, toks, sk, sc, ratio, b, g, target, seed):
    res = []
    for s in SIGMAS:
        T, _ = generate(N, toks, sk, sc, ratio, b, g, s, seed); r = traits(T, layout=False); res.append((abs(r["drift"][0] - target), s, r["drift"]))
    return min(res, key=lambda x: x[0]), res

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]), Path(sys.argv[4]); V = {L: structure(L) for L in "AB"}
    N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    letters = clean(" ".join(pliny(dl, set(range(20, 28))))); toks = respace(letters, random.Random(20261218))
    nB, nA = len(words(V["B"])), len(words(V["A"])); STREAM = {"B": toks[:nB + 3000], "A": toks[nB + 3000:nB + nA + 6000], "C": toks[nB + nA + 6000:2 * nB + nA + 9000]}
    tv = {L: traits(V[L]) for L in "AB"}; dv = {L: dist(V[L]) for L in "AB"}; ratio = {L: edge_ratio(V[L]) for L in "AB"}
    BG = {"A": (2, 3), "B": (2, 0)}
    T0, _ = gen231(N, STREAM["B"], skeleton(V["B"]), 1.0, ratio["B"], 0, 0, 1)
    sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V["B"]))
    print("## T234: Naibbe hybrid with a sliding window over its six spelling tables\n")
    a, _ = gen231(N, STREAM["A"], skeleton(V["A"]), sc, ratio["A"], 2, 3, 7); b_, _ = generate(N, STREAM["A"], skeleton(V["A"]), sc, ratio["A"], 2, 3, None, 7)
    print(f"Control 2, sigma off reproduces T231 exactly: {'PASS' if a == b_ else 'FAIL'}\n")
    skB = skeleton(V["B"]); Tk, _ = generate(N, STREAM["C"], skB, sc, ratio["B"], 2, 0, 1, 99); dk_ = traits(Tk, layout=False)["drift"][0]
    (_, s3, _), r3 = pick(N, STREAM["B"], skB, sc, ratio["B"], 2, 0, dk_, 5)
    print(f"Control 3, target made with sigma 1 (drift {dk_:+.2f}); recovered sigma {sname(s3)}: {'PASS' if s3 == 1 else 'FAIL'} "
          f"(grid drifts: {', '.join(sname(s) + ' ' + f'{d[0]:+.2f}' for _, s, d in r3)})\n", flush=True)
    dk = ["glyphs", "h1", "h2", "len", "sd"]; DL = {"glyphs": "Glyph types (>= 0.1%)", "h1": "h1 (bits)", "h2": "h2, conditional (bits)", "len": "Mean word length", "sd": "SD of word length"}
    TUNED = ("edge", "near", "drift"); UNT = [k for k in CORE if k not in TUNED]
    for L in "AB":
        sk = skeleton(V[L]); b, g = BG[L]; (_, s, _), grid = pick(N, STREAM[L], sk, sc, ratio[L], b, g, tv[L]["drift"][0], 5)
        print(f"### Layout {L}: beta {b}, gamma {g}; chosen sigma {sname(s)} (grid drifts: {', '.join(sname(x) + ' ' + f'{d[0]:+.2f}' for _, x, d in grid)})\n")
        Tp, _ = gen231(N, STREAM[L], sk, sc, ratio[L], b, g, 7); Tw, used = generate(N, STREAM[L], sk, sc, ratio[L], b, g, s, 7)
        ok1 = [N.decode(w) for pg in Tw for p in pg for l in p for w in l] == used
        print(f"Control 1, decodes exactly: {'PASS' if ok1 else 'FAIL'}\n")
        rp, rw = traits(Tp), traits(Tw); qp, qw = dist(Tp), dist(Tw)
        print(f"| Trait | Voynich {L} | T231 hybrid | With window |\n|---|---:|---:|---:|")
        for k in dk:
            f = (lambda v: f"{v:.0f}") if k == "glyphs" else (lambda v: f"{v:.2f}")
            print(f"| {DL[k]} | {f(dv[L][k])} | " + " | ".join(f(q[k]) + (" ✓" if dmatch(k, q[k], dv[L][k]) else " ✗") for q in (qp, qw)) + " |")
        for k in CORE:
            tag = " (tuned)" if k in TUNED else ""
            print(f"| {LABEL[k]}{tag} | {fmt(k, tv[L][k])} | " + " | ".join(fmt(k, r[k]) + (" ✓" if match(k, r[k], tv[L][k]) else " ✗") for r in (rp, rw)) + " |")
        md = [sum(not dmatch(k, q[k], dv[L][k]) for k in dk) for q in (qp, qw)]; mc = [sum(not match(k, r[k], tv[L][k]) for k in UNT) for r in (rp, rw)]
        pages = [[w for p in pg for l in p for w in l] for pg in Tw]; rnd = random.Random(233); pages = [rnd.sample(p, 80) for p in pages if len(p) >= 80]
        (wr, wp), (gr, gp) = both(pages)
        print(f"| Distribution misses (of 5) | - | {md[0]} | {md[1]} |\n| Untuned core misses (of 6) | - | {mc[0]} | {mc[1]} |\n")
        print(f"Exploratory, T233 measure on the window output: word drift {wr:+.2f} (p {wp:.3f}), glyph drift {gr:+.2f} (p {gp:.3f}), ratio {gr / wr if abs(wr) > .02 else float('nan'):.2f}\n", flush=True)
