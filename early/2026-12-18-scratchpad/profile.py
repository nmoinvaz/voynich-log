"""Oddity profile of Voynich, Latin and the T250 model."""
import collections, json, math, random, statistics, sys
from pathlib import Path
W = Path(sys.argv[3]); sys.path.insert(0, str(W))
import t327_oddity_screen2 as S
T = S.T
import t326_opening_key as K
from scorecard import structure, skeleton, words, mean_len
from codebook_models import edge_ratio
from t231_naibbe_hybrid import Naibbe
import t250_layout as L250
import vx

def cmi(xs, ys, zs):
    by = collections.defaultdict(list)
    for x, y, z in zip(xs, ys, zs): by[z].append((x, y))
    n = len(xs); s = 0.0
    for v in by.values():
        c = collections.Counter(v); a = collections.Counter(x for x, _ in v); b = collections.Counter(y for _, y in v); m = len(v)
        s += m / n * sum(k / m * math.log2(k * m / (a[x] * b[y])) for (x, y), k in c.items())
    return s

def cond(paras, seed):
    """Exploratory conditional checks on adjacent in-line pairs, null keeps the conditioning value (paragraph, place, value)."""
    feats, pr = S.pairings(paras); p = pr["word i -> word i+1"]; A = [a for a, _, _ in p]; B = [b for _, b, _ in p]
    F, L, Wd = feats["F"], feats["L"], feats["word"]; r = random.Random(seed)
    core = lambda b: Wd[b][1:-1] if len(Wd[b]) > 2 else ("-",)
    tests = {"ends agree | next F": (lambda bb: cmi([L[a] for a in A], [L[b] for b in bb], [F[b] for b in bb]), lambda i: F[B[i]]),
             "end -> next core | next F": (lambda bb: cmi([L[a] for a in A], [core(b) for b in bb], [F[b] for b in bb]), lambda i: F[B[i]]),
             "junction | own F": (lambda bb: cmi([L[a] for a in A], [F[b] for b in bb], [F[a] for a in A]), lambda i: F[A[i]])}
    out = {}
    for k, (f, key) in tests.items():
        g = collections.defaultdict(list)
        for i, (_, _, s) in enumerate(p): g[(s[0], s[2], key(i))].append(i)
        o = f(B); nul = []
        for _ in range(100):
            nb = B[:]
            for idx in g.values():
                v = [B[i] for i in idx]; r.shuffle(v)
                for i, x in zip(idx, v): nb[i] = x
            nul.append(f(nb))
        out[k] = (o - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9)
    return out

def profile(paras, seed):
    R = {(d["pairing"], d["fx"], d["fy"]): d for d in T.screen(paras, seed)}
    g = lambda k, f: R[k][f]
    pr = dict(junction=g(("word i -> word i+1", "L", "F"), "mi_z"), junction_same=g(("word i -> word i+1", "L", "F"), "same_O") / g(("word i -> word i+1", "L", "F"), "same_E"),
              break_junction=g(("line end -> next line start", "L", "F"), "mi_z"), margin=g(("line start -> next line start", "F", "F"), "mi_z"),
              margin_same=g(("line start -> next line start", "F", "F"), "same_O") / g(("line start -> next line start", "F", "F"), "same_E"),
              repeat_word=g(("word i -> word i+1", "word", "word"), "same_O") / g(("word i -> word i+1", "word", "word"), "same_E"))
    pr.update(cond(paras, seed)); pr["opening key"] = K.test(paras, 0, (2, 5), 6, seed)["z"]
    return pr

def from_model(T_, prefix):
    out = []
    for pi, pg in enumerate(T_):
        for para in pg:
            lines = [[tuple(vx.glyphs(w)) if isinstance(w, str) else tuple(w) for w in l] for l in para]
            lines = [l for l in lines if l]
            if lines: out.append(dict(page=f"{prefix}{pi}", sec=None, lines=lines))
    return out

if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); rows = T.zl_lines(repo); hdr = T.headers(repo); lang = sys.argv[5]
    bib, dl = Path(sys.argv[2]), Path(sys.argv[4]); rd = W.parent / "results"
    P = T.build(rows, lang, hdr); res = {"Voynich": profile(P, 3), "Latin": profile(T.latin(P, T.pliny(dl, range(20, 28)), 0 if lang == "A" else 60000), 3)}
    V = structure(lang); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][lang]; Bt, G, Sg = cfg["beta"], cfg["gamma"], cfg["sigma"]
    toks = L250.setup(N, V, "German", bib, dl, lang)
    T0, _ = L250.generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    hab = dict(delta=.3, lam=1.15 if lang == "A" else 1.3, phi=1 if lang == "A" else .05)
    for seed in (7, 8):
        Tm, _ = L250.generate(N, toks, sk, sc, ratio, Bt, G, Sg, seed, **hab); res[f"T250 model s{seed}"] = profile(from_model(Tm, "m"), 3)
    for k, v in res.items(): print(json.dumps(dict(lang=lang, text=k, **v)), flush=True)
