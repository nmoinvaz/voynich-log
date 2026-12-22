import sys, time, numpy as np, csv
sys.path.insert(0, sys.argv[1]); from t879_pilot_dec import *
P = T.load("/Users/nathan/Source/voynich-research")
for name in ("ZL3b-A", "IT2a-B"):
    r, L = name.split("-"); c = T.Cell(P[r][0][L]); A = Arm(c); rng = T.nrng("pilot3:" + name); prof = glyph_profiles(c, A)
    A.null_n(rng, 1000)
    for tgt in (-.10, -.15):
        m = T.calibrate(c, "alt", tgt, f"pilot3:{name}:cal:{tgt}"); g, u = T.plant_inputs(c, "alt", rng, 8)
        base = [perm_from_key(c, np.sqrt(1 - m) * g[i] + np.sqrt(m) * u[0]) for i in range(8)]
        b = np.mean([c.delta(c.z[p]) for p in base]); print(name, "alt base target", tgt, "m %.3f" % m, "full %.4f" % b, flush=True)
        for kind, qs, K in (("near", (.1, .2, .3, .5), 0), ("junction", (.5, 1.0), 6), ("junction", (1.0,), 30)):
            for q in qs:
                res = []
                for p0 in base[:6]:
                    p = near_swap(c, A, p0, q, rng) if kind == "near" else junction_swap(c, A, p0, q, K, rng, prof)
                    z = c.z[p]; t = A.t[p]; dj, _ = A.jstats(z, t); res.append([c.delta(z), A.delta_n(z, t), dj])
                print("  %s q=%s K=%s: full %.4f  armN %.4f  armJ %.4f" % ((kind, q, K) + tuple(np.mean(res, 0))), flush=True)
