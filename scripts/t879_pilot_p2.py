import sys, time, numpy as np, csv
sys.path.insert(0, sys.argv[1]); from t879_pilot_dec import *
P = T.load("/Users/nathan/Source/voynich-research"); tg = {r["cell"]: float(r["target_delta"]) for r in csv.DictReader(open("/Users/nathan/Source/voynich-log-wt/t865/results/t865/nullsd.csv"))}
for name in ("ZL3b-A", "IT2a-B"):
    r, L = name.split("-"); c = T.Cell(P[r][0][L]); A = Arm(c); rng = T.nrng("pilot2:" + name); prof = glyph_profiles(c, A)
    nl = A.null_n(rng, 2000); target = tg[name]; print(name, "target", target, flush=True)
    base = [perm_from_key(c, rng.standard_normal(c.n)) for _ in range(12)]
    for kind in ("near", "junction"):
        for q in (.1, .3, .6, 1.0):
            res = []
            for b in base[:8]:
                p = near_swap(c, A, b, q, rng) if kind == "near" else junction_swap(c, A, b, q, 6, rng, prof)
                z = c.z[p]; t = A.t[p]; dj, _ = A.jstats(z, t); res.append([c.delta(z), A.delta_n(z, t), dj, float(A.isnear(t[A.a], t[A.a + 1]).mean())])
            m = np.mean(res, 0); print(f" {kind} q={q}: full %.4f  armN %.4f  armJ %.4f  near-pair share %.3f" % tuple(m), flush=True)
