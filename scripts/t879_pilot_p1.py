import sys, time, numpy as np
sys.path.insert(0, sys.argv[1]); from t879_pilot_dec import *
P = T.load("/Users/nathan/Source/voynich-research")
for name in ("ZL3b-A", "IT2a-B"):
    r, L = name.split("-"); c = T.Cell(P[r][0][L]); A = Arm(c); rng = T.nrng("pilot1:" + name)
    t0 = time.time(); nl = A.null_n(rng, 2000); print(name, "n", c.n, "types", A.T, "near type pairs", len(A.nk) // 1, "null_n sd %.5f" % nl.std(), "kept pairs %.0f of %d" % (A.nEN, len(A.a)), "%.1fs" % (time.time() - t0), flush=True)
    # scramble arm N delta sd and J sd, L sd
    d_n = []; sdj = []; dj = []
    for i in range(12):
        o = c.order(rng)[0]; z = c.z[o]; t = A.t[o]; d_n.append(A.delta_n(z, t)); d, cls = A.jstats(z, t); dj.append(d)
        if i < 3: nz, e = A.j_null_sd(z, cls, rng, 200); sdj.append(nz.std())
    print(" scramble arm N delta mean %.4f sd %.4f; arm J delta mean %.4f sd %.4f; J null sd (200 draws) %s classes %d" % (np.mean(d_n), np.std(d_n), np.mean(dj), np.std(dj), np.round(sdj, 4), cls.max() + 1))
    nll = A.lag_null(rng, 2000); E, N = A.lag_expect(); print(" lag2-5 pairs", N, "null sd %.5f" % nll.std(), "mean %.5f" % nll.mean(), flush=True)
