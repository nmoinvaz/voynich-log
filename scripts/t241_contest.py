"""T241: contest of source texts x mechanisms (window hybrid W, nomenclator N) for closeness to the Voynich.
Usage: t241_contest.py REPO BIBLES WORK DL TEXT MECH OUTDIR   (one entry; writes OUTDIR/TEXT__MECH.json)"""
import json, math, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import CORE, structure, skeleton, words, mean_len, traits, match  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t229_period import dist, dmatch  # noqa: E402
from t231_naibbe_hybrid import CARDS, Naibbe, clean, one_edit  # noqa: E402
from t234_window_hybrid import table_opts, ORDER  # noqa: E402
from t235_fine import obj, DK, TUNED  # noqa: E402

import os
BETAS, GAMMAS, SIGMAS = ((1.5,), (1,), (3,)) if os.environ.get("T241_QUICK") else ((1, 1.5, 2), (0, .5, 1, 1.5, 2), (2, 3))

def plain_words(name, bib, dl):
    if name.startswith("Pliny"): ws = [clean(w) for w in pliny(dl, set(range(20, 28)))]
    else: ws = [clean(w) for w in bible_u(bib, name.split()[0])][30000:]
    ws = [w for w in ws if w]
    if name.endswith(" shuffled"): out = []; rnd = random.Random(41); [out.extend(rnd.sample(ws[i:i + 2000], len(ws[i:i + 2000]))) for i in range(0, len(ws), 2000)]; ws = out
    if name.endswith(" iid letters"):
        c = Counter("".join(ws)); ks = list(c); rnd = random.Random(42); s = "".join(rnd.choices(ks, [c[k] for k in ks], k=len("".join(ws))))
        L = [len(w) for w in ws]; out, i = [], 0
        for n in L: out.append(s[i:i + n]); i += n
        ws = out
    return ws

def units(ws, codebook, rnd):
    """Plaintext words -> tokens: ('C', word) for codebook words; other words' letters run together (spaces dropped, as in
    Naibbe) and are respaced 17/36 into units, breaking only at codebook words."""
    out, run = [], ""

    def flush(s):
        i = 0
        while i < len(s):
            if i == len(s) - 1 or rnd.random() < 17 / 36: out.append(("L", s[i])); i += 1
            else: out.append(("L", s[i:i + 2])); i += 2

    for w in ws:
        if w in codebook: flush(run); run = ""; out.append(("C", w))
        else: run += w
    flush(run)
    return out

class Codebook:
    def __init__(self, V, N, ws, K):
        prod = set(N.uni) | set(N.cat)
        vc = Counter(w for pg in V for para in pg for ln in para for w in ln); stems = Counter(); first = {}
        for w, c in vc.items():
            if len(w) < 2: continue
            stems[w[1:]] += c; first.setdefault(w[1:], Counter())[w[0]] += c
        bad = {s for s in first if any((g,) + s in prod for g in first[s])}
        elig = [s for s, _ in stems.most_common() if s not in bad]
        top = [w for w, _ in Counter(ws).most_common(K)]; self.code = dict(zip(top, elig)); self.first = first
        self.back = {s: w for w, s in self.code.items()}; self.prod = prod

    def decode(self, N, t):
        if t in self.prod: return ("L", N.decode(t))
        return ("C", self.back[t[1:]])

def generate(N, CB, toks, sk, scale, ratio, beta, gamma, sigma, seed):
    rnd = random.Random(seed); T, i, used, cache = [], 0, [], {}; total = min(sum(n for pg in sk for n, _ in pg), len(toks))

    def choose(tok, cur, c):
        kind, x = tok
        if kind == "C":
            s = CB.code[x]; opts = [((g,) + s, n) for g, n in CB.first[s].items()]
        else:
            if x not in cache: cache[x] = table_opts(N, x)
            opts = []
            for w, ts in cache[x]:
                v = 1.0
                for t in ts: v *= CARDS[ORDER[t]] * math.exp(-(t - c) ** 2 / (2 * sigma ** 2))
                opts.append((w, v))
        ws = []
        for w, v in opts:
            if cur:
                v *= ratio(cur[-1][-1], w[0]) ** beta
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

def misses(r, q, tv, dv): return {k for k in CORE if not match(k, r[k], tv[k])} | {k for k in DK if not dmatch(k, q[k], dv[k])}

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]); text, mech, outdir = sys.argv[5], sys.argv[6], Path(sys.argv[7])
    V = {L: structure(L) for L in "AB"}; N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    ws = plain_words(text, bib, dl); half = len(ws) // 2; WS = {"B": ws[:half], "A": ws[half:]}
    tv = {L: traits(V[L], layout=False) for L in "AB"}; dv = {L: dist(V[L]) for L in "AB"}; ratio = {L: edge_ratio(V[L]) for L in "AB"}
    Ks = (0,) if mech == "W" else (100, 400); res = {"text": text, "mech": mech, "layouts": {}}
    for L in "AB":
        sk = skeleton(V[L]); best = None
        for K in Ks:
            CB = Codebook(V[L], N, WS[L], K); toks = units(WS[L], CB.code, random.Random(20261218))
            T0, _ = generate(N, CB, toks, sk, 1.0, ratio[L], 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V[L]))
            for b in BETAS:
                for g in GAMMAS:
                    for s in SIGMAS:
                        T, _ = generate(N, CB, toks, sk, sc, ratio[L], b, g, s, 5); r = traits(T, layout=False); d = obj(r, tv[L])
                        if best is None or d < best[0]: best = (d, K, b, g, s, sc)
        d, K, b, g, s, sc = best; CB = Codebook(V[L], N, WS[L], K); toks = units(WS[L], CB.code, random.Random(20261218))
        T, used = generate(N, CB, toks, sk, sc, ratio[L], b, g, s, 7); r = traits(T, layout=False); q = dist(T)
        dec = [CB.decode(N, w) for pg in T for p in pg for l in p for w in l] == used
        m = misses(r, q, tv[L], dv[L])
        res["layouts"][L] = {"K": K, "beta": b, "gamma": g, "sigma": s, "objective": d, "decodes": dec, "missed": sorted(m),
                             "untuned_missed": sorted(m - set(TUNED)), "wordmi": r["wordmi"], "tokens": len(used),
                             "code_share": sum(t[0] == "C" for t in used) / max(1, len(used))}
        print(text, mech, L, res["layouts"][L], file=sys.stderr, flush=True)
    outdir.mkdir(parents=True, exist_ok=True); (outdir / f"{text.replace(' ', '_')}__{mech}.json").write_text(json.dumps(res, indent=1))
