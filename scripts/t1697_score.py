"""T1697 score: cells, z, r, exact null mean, permutation p. Args: DL OUT NPERM1 NPERM2."""
import sys, json, math, random
sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0] if "/" in sys.argv[0] else ".")
import t1697_lib as L
from fractions import Fraction

dl, out = sys.argv[1], sys.argv[2]
n1, n2 = int(sys.argv[3]), int(sys.argv[4])
lines, _ = L.load(dl + "/ivtff/IT2a-n.txt", "sep", "@+")
toks, both = L.build_tokens(lines)
N, K, cells = L.strata_and_cells(toks)
pageinfo = {}
for page, lang, sec, words in lines:
    pageinfo[page] = (lang, sec)

cellv = {}
for (page, cls), c in cells.items():
    O, E, V = L.cell_EV(c, N, K)
    cellv[(page, cls)] = (O, E, V)

res = {"tokens_in_twins": len(toks), "strata": len(N), "words_in_both_classes": both,
       "cells_total": len(cellv)}

# T1679 check: V >= 1
def z(k):
    O, E, V = cellv[k]
    return (O - float(E)) / math.sqrt(float(V))
c1 = [k for k in sorted(cellv) if cellv[k][2] >= 1]
z2 = [z(k) ** 2 for k in c1]
def grp(f):
    ks = [k for k in c1 if f(k)]
    return len(ks), (sum(z(k) ** 2 for k in ks) / len(ks) if ks else None)
res["t1679"] = {
    "cells": len(c1), "pages": len({k[0] for k in c1}), "mean_z2": sum(z2) / len(z2),
    "e": grp(lambda k: k[1] == "e"), "i": grp(lambda k: k[1] == "i"),
    "A": grp(lambda k: pageinfo[k[0]][0] == "A"), "B": grp(lambda k: pageinfo[k[0]][0] == "B"),
    "eA": grp(lambda k: k[1] == "e" and pageinfo[k[0]][0] == "A"),
    "eB": grp(lambda k: k[1] == "e" and pageinfo[k[0]][0] == "B"),
    "iA": grp(lambda k: k[1] == "i" and pageinfo[k[0]][0] == "A"),
    "iB": grp(lambda k: k[1] == "i" and pageinfo[k[0]][0] == "B"),
}
# entered pages
pages = sorted({k[0] for k in cellv})
ent = [p for p in pages if (p, "e") in cellv and (p, "i") in cellv
       and cellv[(p, "e")][2] >= 2 and cellv[(p, "i")][2] >= 2]
x = [z((p, "e")) for p in ent]
y = [z((p, "i")) for p in ent]
r = L.pearson(x, y)
keys = [pageinfo[p] for p in ent]
groups = L.groups_of(keys)
P = L.Perm(groups)
P.setup(x, y)
exact_mean = P.exact_mean(groups)
agree = sum(1 for a, b in zip(x, y) if (a > 0 and b > 0) or (a < 0 and b < 0))
# exact null mean of agreement
ex_ag = 0.0
for g in groups:
    px = sum(1 for i in g if x[i] > 0) / len(g); nx = sum(1 for i in g if x[i] < 0) / len(g)
    py = sum(1 for i in g if y[i] > 0) / len(g); ny = sum(1 for i in g if y[i] < 0) / len(g)
    ex_ag += len(g) * (px * py + nx * ny)
res["entered"] = {"pages": len(ent), "r": r, "exact_null_mean_r": exact_mean,
                  "groups": len(groups), "singleton_groups": sum(1 for g in groups if len(g) == 1),
                  "languages": {l: sum(1 for k in keys if k[0] == l) for l in sorted({k[0] for k in keys})},
                  "sign_agree": agree, "exact_null_mean_agree": ex_ag,
                  "zero_scores": sum(1 for a in x + y if a == 0),
                  "pages_list": ent, "x": x, "y": y, "group_keys": [list(k) for k in keys]}
def mc(seed, n):
    rng = random.Random(seed)
    rs = P.draw(rng, n)
    ge = sum(1 for v in rs if v >= r - 1e-9)
    rs_sorted = sorted(rs)
    q = lambda f: rs_sorted[min(n - 1, int(math.ceil(f * n)) - 1)]
    # sign agreement null is computed on the same shuffles in a second pass below
    return {"n": n, "seed": seed, "ge": ge, "p": (1 + ge) / (n + 1), "mean": sum(rs) / n,
            "sd": math.sqrt(sum((v - sum(rs) / n) ** 2 for v in rs) / (n - 1)),
            "q95": q(.95), "q99": q(.99), "max": rs_sorted[-1],
            "dens_q95": (q(.95 + 0.01) - q(.95 - 0.01)) / 0.02,
            "dens_q99": (q(.99 + 0.005) - q(.99 - 0.005)) / 0.01 if n >= 1000 else None}
res["mc_like"] = mc(1697, n1)
res["mc_big"] = mc(16970, n2)
# sign agreement p by shuffling x within groups
def agree_mc(seed, n):
    rng = random.Random(seed)
    xx = x[:]
    ge = 0
    tot = 0
    for _ in range(n):
        xs = xx[:]
        for g in P.groups:
            v = [xx[i] for i in g]; rng.shuffle(v)
            for i, a in zip(g, v):
                xs[i] = a
        a = sum(1 for p_, q_ in zip(xs, y) if (p_ > 0 and q_ > 0) or (p_ < 0 and q_ < 0))
        tot += a
        if a >= agree:
            ge += 1
    return {"n": n, "ge": ge, "p": (1 + ge) / (n + 1), "mean_agree": tot / n / len(y)}
res["agree_mc"] = agree_mc(16975, min(n2, 200000))
json.dump(res, open(out + "/count.json", "w"), indent=1, sort_keys=True)
print(json.dumps({k: res[k] for k in ("t1679", "mc_like", "mc_big", "agree_mc")}, indent=1))
e = res["entered"]; print({k: e[k] for k in ("pages", "r", "exact_null_mean_r", "languages", "sign_agree", "exact_null_mean_agree", "singleton_groups", "zero_scores", "groups")})
