import sys, time, numpy as np, csv
sys.path.insert(0, sys.argv[1]); from t879_pilot_dec import *
P = T.load("/Users/nathan/Source/voynich-research")
name = sys.argv[2]; r, L = name.split("-"); c = T.Cell(P[r][0][L]); A = Arm(c); rng = T.nrng("pilot4:" + name); prof = prof_std(c, A); A.null_n(rng, 1000)
def ev(K, a, b, g, reps=5):
    res = []
    for _ in range(reps):
        p = seq_plant(c, A, rng, K, a, b, g, prof); z = c.z[p]; t = A.t[p]; dj, _ = A.jstats(z, t); res.append([c.delta(z), A.delta_n(z, t), dj])
    return np.mean(res, 0)
t0 = time.time()
for K, a, b, g in ((8, 0, 0, 0), (8, 1, 0, 0), (8, .3, 0, 0), (16, .3, 0, 0), (16, .1, 0, 0), (8, 0, 1, 0), (16, 0, 1, 0), (8, 0, 0, 1), (8, 0, 0, 3), (16, 0, 0, 3)):
    print("K=%d alpha=%s beta=%s gamma=%s: full %.4f armN %.4f armJ %.4f" % ((K, a, b, g) + tuple(ev(K, a, b, g))), "%.0fs" % (time.time() - t0), flush=True)
