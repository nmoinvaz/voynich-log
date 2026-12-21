import random, sys, collections
from pathlib import Path
sys.path.insert(0, sys.argv[3])
import mx
mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve()
fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
import fabriquer as F1, fabriquer3 as F3
sys.argv = argv
V = F3.B.voynich("ZL", "B"); toks = [w for pg in V for l in pg for w in l if w]
half = len(toks) // 2; A, Bh = toks[:half], toks[half:]; VA = set(A)
r = random.Random(1); ENDS = ["aiin", "ain", "iin", "edy", "eedy", "eey", "ey", "dy", "ar", "or", "al", "ol", "am", "y", "r", "l", "s", "n", "m"]
def tail_cut(w):
    for e in sorted(ENDS, key=len, reverse=True):
        if w.endswith(e) and len(w) > len(e): return len(w) - len(e)
    return None
GALL = "ktpf"
def head_cut(w):  # after onset: q/o/d/s/y/l prefix then ch/sh/gallows
    i = 0
    if w.startswith("qo"): i = 2
    elif w[:1] in "odsyl": i = 1
    for g in ("ckh", "cth", "cph", "cfh", "ch", "sh", "k", "t", "p", "f"):
        if w.startswith(g, i): return i + len(g)
    return i if i else None
res = collections.Counter(); n = 0
for _ in range(20000):
    i = r.randrange(60, len(Bh)); w = Bh[i]; v = Bh[i - 1 - int(r.expovariate(1 / 20)) % 59]
    if w == v: continue
    n += 1
    res["copy as-is"] += w in VA
    res["one retouch"] += F1.retoucher(w, r) in VA
    a, b = r.randint(1, max(1, len(w) - 1)), r.randint(1, max(1, len(v) - 1)); res["splice random cut"] += (w[:a] + v[b:]) in VA
    a, b = tail_cut(w), tail_cut(v)
    if a is not None and b is not None and w[a:] != v[b:]: res["swap ending"] += (w[:a] + v[b:]) in VA; res["_n_end"] += 1
    a, b = head_cut(w), head_cut(v)
    if a is not None and b is not None and w[:a] != v[:b]: res["swap onset"] += (v[:b] + w[a:]) in VA; res["_n_on"] += 1
print("| operation on a B-half-2 word | share landing on a B-half-1 form |\n|---|---:|")
for k in ("copy as-is", "one retouch", "splice random cut"): print(f"| {k} | {res[k]/n:.3f} |")
print(f"| swap ending (n {res['_n_end']}) | {res['swap ending']/res['_n_end']:.3f} |")
print(f"| swap onset (n {res['_n_on']}) | {res['swap onset']/res['_n_on']:.3f} |")
