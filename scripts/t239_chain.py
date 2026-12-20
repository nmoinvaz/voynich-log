"""T239: does each word start from an offset set by the previous word's end (chained cipher) or from a flow preference?
Usage: t239_chain.py REPO BIBLES WORK DL"""
import math, random, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t231_naibbe_hybrid import Naibbe, clean, respace, generate as gen231  # noqa: E402
from t234_window_hybrid import generate as gen234  # noqa: E402

def chain(T):
    init = Counter(ln[i][0] for pg in T for para in pg for ln in para for i in range(len(ln)))
    cyc = sorted(c for c, v in init.items() if v >= .005 * sum(init.values())); pos = {c: i for i, c in enumerate(cyc)}
    rank = {c: i for i, c in enumerate(sorted({w[-1] for pg in T for para in pg for ln in para for w in ln}))}
    out = []
    for pg in T:
        npg = []
        for para in pg:
            npara = []
            for ln in para:
                nl = []
                for i, w in enumerate(ln):
                    k = rank[ln[i - 1][-1]] if i else 0
                    nl.append(((cyc[(pos[w[0]] + k) % len(cyc)],) + tuple(w[1:])) if w[0] in pos else w)
                npara.append(nl)
            npg.append(npara)
        out.append(npg)
    return out

def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values() if v)

def sub_entropy(items, n, reps, rnd):
    return sum(H(Counter(rnd.sample(items, n))) for _ in range(reps)) / reps

def profile_spread(groups, rnd, n=200, k=10):
    alph = sorted({g for v in groups.values() for g in v}); L = len(alph)
    def spread(vecs):
        m = [sum(v[i] for v in vecs) / len(vecs) for i in range(L)]; return sum(sum(abs(a - b) for a, b in zip(v, m)) for v in vecs) / len(vecs)
    def sorted_vec(xs):
        c = Counter(xs); v = sorted(c.values(), reverse=True) + [0] * (L - len(c)); return [x / n for x in v]
    real = sum(spread([sorted_vec(rnd.sample(v, n)) for v in groups.values()]) for _ in range(k)) / k
    pooled = [sum(sorted_vec(rnd.sample(v, n))[i] for v in groups.values() for _ in range(3)) / (3 * len(groups)) for i in range(L)]
    idx = list(range(L)); null = []
    for _ in range(200):
        null.append(sum(spread([sorted_vec(rnd.choices(idx, pooled, k=n)) for _ in groups]) for _ in range(k)) / k)
    return real, sum(null) / len(null), (1 + sum(x >= real for x in null)) / 201

def analyse(T, seed=9):
    rnd = random.Random(seed); by = defaultdict(list); li = []
    for pg in T:
        for para in pg:
            for j, ln in enumerate(para):
                if not ln: continue
                if j > 0: li.append(ln[0][0])
                for a, b in zip(ln, ln[1:]): by[a[-1]].append(b[0])
    g200 = {e: v for e, v in by.items() if len(v) >= 200}
    real, nullm, p = profile_spread(g200, rnd)
    g300 = {e: v for e, v in by.items() if len(v) >= 300}; tot = sum(len(v) for v in g300.values())
    he = sum(len(v) / tot * sub_entropy(v, 300, 50, rnd) for v in g300.values())
    hl = sub_entropy(li, 300, 50, rnd); hm = sub_entropy([x for v in by.values() for x in v], 300, 50, rnd)
    return len(g200), real, nullm, p, hl, he, hm

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]), Path(sys.argv[4]); V = {L: structure(L) for L in "AB"}
    la = [tuple(w) for w in vx.bible("Latin")]; skB = skeleton(V["B"]); latB = wrap_into(la[30000:], skB, mean_len(la[:20000]) / mean_len(words(V["B"])))
    N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    toks = respace(clean(" ".join(pliny(dl, set(range(20, 28))))), random.Random(20261218)); nB = len(words(V["B"])); ratio = edge_ratio(V["B"])
    T0, _ = gen231(N, toks[:nB + 3000], skB, 1.0, ratio, 0, 0, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V["B"]))
    hyb, _ = gen234(N, toks[:nB + 3000], skB, sc, ratio, 1.5, 1, 3, 7)
    print("## T239: chained offset or flow preference?\n\nS1: spread of the sorted first-glyph profiles after each end vs a same-shape null. "
          "S2: entropy of line-initial first glyphs (non-first lines) vs mean entropy after each end.\n")
    print("| Text | Ends | S1 spread | Same-shape null | S1 p | H line-initial | H after an end (mean) | S2 gap | H mid-line (all) |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for name, T in (("Control: Latin, plain", latB), ("Control: Latin with a chained offset (must look chain-like)", chain(latB)),
                    ("Control: window hybrid, flow preference (must not)", hyb), ("Voynich A", V["A"]), ("Voynich B", V["B"])):
        n, real, nullm, p, hl, he, hm = analyse(T)
        print(f"| {name} | {n} | {real:.3f} | {nullm:.3f} | {p:.3f} | {hl:.2f} | {he:.2f} | {hl - he:+.2f} | {hm:.2f} |", flush=True)
    print()
