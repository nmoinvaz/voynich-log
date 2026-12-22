import sys, numpy as np
sys.path.insert(0, sys.argv[1]); from t879_pilot_dec import *
P = T.load("/Users/nathan/Source/voynich-research")
name = sys.argv[2]; r, L = name.split("-"); c = T.Cell(P[r][0][L]); A = Arm(c); rng = T.nrng("pilot7:" + name); prof = prof_std(c, A); A.null_n(rng, 1000)
def ev(K, a, b, g, reps=5):
    res = []
    for _ in range(reps):
        p = seq_plant(c, A, rng, K, a, b, g, prof); z = c.z[p]; t = A.t[p]; dj, _ = A.jstats(z, t); res.append([c.delta(z), A.delta_n(z, t), dj])
    return np.mean(res, 0)
print(name)
for K in (16,):
    for a in (.03, .05, .07):
        for kind, vals in (("beta", (2, 4, 8)), ("gamma", (3, 6, 12))):
            for v in vals:
                b, g = (v, 0) if kind == "beta" else (0, v)
                print("K=%d alpha=%s %s=%s: full %.4f armN %.4f armJ %.4f" % ((K, a, kind, v) + tuple(ev(K, a, b, g))), flush=True)
