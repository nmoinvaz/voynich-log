import sys, numpy as np
sys.path.insert(0, sys.argv[1]); from t879_pilot_dec import *
P = T.load("/Users/nathan/Source/voynich-research")
name = sys.argv[2]; r, L = name.split("-"); c = T.Cell(P[r][0][L]); A = Arm(c); rng = T.nrng("pilot9:" + name)
nl = A.null_n(rng, 2000); nll = A.lag_null(rng, 2000); sdj = []
for i in range(3):
    o = c.order(rng)[0]; z = c.z[o]; t = A.t[o]; d, cls = A.jstats(z, t); nz, _ = A.j_null_sd(z, cls, rng, 200); sdj.append(nz.std())
print(name, "null sd: full %.4f armN %.4f armJ %.4f lag2-5 %.4f" % (T.Cell.nulls(c, rng, 500).std(), nl.std(), np.mean(sdj), nll.std()), flush=True)
def ma(W, n, rng, k):
    e = rng.standard_normal((k, n + W)); cs = np.cumsum(e, 1); cs = np.concatenate([np.zeros((k, 1)), cs], 1); return (cs[:, W:W + n] - cs[:, :n]) / np.sqrt(W)
def run(W, m, k=12):
    g = rng.standard_normal((k, c.n)); w = ma(W, c.n, rng, k); res = []
    for i in range(k):
        p = perm_from_key(c, np.sqrt(1 - m) * g[i] + np.sqrt(m) * w[i]); z = c.z[p]; res.append([c.delta(z), A.lag_delta(z)] + [(A.lag_x(z, [q]) - sum((np.bincount(c.page[A.lagpairs[q]], minlength=c.P) * (c.S ** 2 - c.Q) / np.maximum(c.n_p * (c.n_p - 1), 1))) ) / (len(A.lagpairs[q]) * c.s2) for q in range(2, 6)])
    return np.mean(res, 0)
for W in (2, 6):
    for m in (.1, .3, .6):
        print(" MA window %d m=%.1f: lag1 %.4f pooled lag2-5 %.4f | lags 2,3,4,5: %s" % ((W, m) + tuple(run(W, m)[:2]) + (np.round(run(W, m)[2:], 4),)), flush=True)
