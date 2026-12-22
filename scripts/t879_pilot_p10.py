import sys, numpy as np, csv
sys.path.insert(0, sys.argv[1]); from t879_pilot_dec import *
P = T.load("/Users/nathan/Source/voynich-research"); tg = {r["cell"]: float(r["target_delta"]) for r in csv.DictReader(open("/Users/nathan/Source/voynich-log-wt/t865/results/t865/nullsd.csv"))}
name = sys.argv[2]; r, L = name.split("-"); c = T.Cell(P[r][0][L]); A = Arm(c); rng = T.nrng("pilot10:" + name); A.null_n(rng, 1000)
m = T.calibrate(c, "same", tg[name], f"pilot10:{name}:cal"); g, u = T.plant_inputs(c, "same", rng, 12); res = []
for i in range(12):
    p = perm_from_key(c, np.sqrt(1 - m) * g[i] + np.sqrt(m) * u[i]); z = c.z[p]; t = A.t[p]; dj, cls = A.jstats(z, t); res.append([c.delta(z), A.delta_n(z, t), dj, A.lag_delta(z)])
print(name, "same plant target %.4f m=%.3f" % (tg[name], m), "full/armN/armJ/lag2-5:", np.round(np.mean(res, 0), 4))
