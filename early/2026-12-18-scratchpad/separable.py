import collections, json, random, statistics, sys
from pathlib import Path
W = Path(sys.argv[3]); sys.path.insert(0, str(W))
import t331_edge_chained as C
S, T = C.S, C.T
import t250_layout as L250
from scorecard import structure, skeleton, words, mean_len
from codebook_models import edge_ratio
from t231_naibbe_hybrid import Naibbe

def sep(paras, seed, nperm=100):
    feats, pr = S.pairings(paras); p = pr["word i -> word i+1"]; A = [a for a, _, _ in p]; B = [b for _, b, _ in p]
    F, L, Wd = feats["F"], feats["L"], feats["word"]; rest = lambda b: Wd[b][1:] or ("-",); r = random.Random(seed)
    keep = [i for i in range(len(p)) if len(Wd[B[i]]) >= 2]
    tests = {"prev end -> first glyph | rest of word": (lambda bb: C.cmi([L[A[i]] for i in keep], [F[bb[i]] for i in keep], [rest(bb[i]) for i in keep]), lambda i: rest(B[i])),
             "prev end -> rest of word | first glyph": (lambda bb: C.cmi([L[A[i]] for i in keep], [rest(bb[i]) for i in keep], [F[bb[i]] for i in keep]), lambda i: F[B[i]])}
    out = {}
    for k, (f, key) in tests.items():
        g = collections.defaultdict(list)
        for i in keep: g[(p[i][2][0], p[i][2][2], key(i))].append(i)
        o = f(B); nul = []
        for _ in range(nperm):
            nb = B[:]
            for idx in g.values():
                v = [B[i] for i in idx]; r.shuffle(v)
                for i, x in zip(idx, v): nb[i] = x
            nul.append(f(nb))
        out[k] = round((o - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9), 1)
    rc = collections.defaultdict(set)
    for w in Wd:
        if len(w) >= 2: rc[w[1:]].add(w[0])
    tok = collections.Counter(Wd[b][1:] for b in B if len(Wd[b]) >= 2)
    out["first glyphs per rest (token-weighted mean)"] = round(sum(len(rc[k]) * v for k, v in tok.items()) / sum(tok.values()), 2)
    return out

T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); lang = sys.argv[5]; bib, dl = Path(sys.argv[2]), Path(sys.argv[4])
P = T.build(T.zl_lines(repo), lang, T.headers(repo)); print(lang, "Voynich", sep(P, 3), flush=True)
print(lang, "Latin", sep(T.latin(P, T.pliny(dl, range(20, 28)), 0 if lang == "A" else 60000), 3), flush=True)
V = structure(lang); sk = skeleton(V); ratio = edge_ratio(V); M = C.margin_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
cfg = json.loads((W.parent / "results/t241/German__W.json").read_text())["layouts"][lang]
toks = L250.setup(N, V, "German", bib, dl, lang); T0, _ = L250.generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
TT, _ = C.generate(N, toks, sk, sc, ratio, M, cfg["beta"], cfg["gamma"], cfg["sigma"], 7, mu=1, copy=True, lam=1.15 if lang == "A" else 1.3, phi=1 if lang == "A" else .05)
print(lang, "T331 model", sep(C.as_paras(TT), 3), flush=True)
