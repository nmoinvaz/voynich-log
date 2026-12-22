"""T912 pilot on a re-dealt copy only: bootstrap upper bound of d and the held-reading d of a source plant."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, t912_template as M
T = M.T
P = T.load(sys.argv[1]); name = sys.argv[2]; r_, L = name.split("-")
c = M.Cell(P[r_][0][L]); rng = M.nrng("pilot:free")
nb = c.nulls(rng, 2000, False); nh = c.nulls(rng, 2000, True); e0h = c.e0(c.kt0, c.gl0, True)
pref = M.prefs(c)
for lab, a in (("null", 0.), ("src", 0.0434), ("src2", 0.06), ("src3", 0.08)):
    his, dbs, dhs = [], [], []
    for k in range(20):
        src = M.source_src(c, a, rng.random(c.n), pref); kt, gl = c.state(src); Q = c.Q(kt)
        dbs.append(c.dval(Q, c.E0b)); dhs.append(c.dval(Q, c.e0(kt, gl, True)))
        his.append(float(np.quantile(c.boot(rng, kt, 1000), .975)))
    print(lab, "db", round(np.mean(dbs), 4), "dh", round(np.mean(dhs), 4), "boot_hi", round(np.mean(his), 4), "min", round(min(his), 4), "max", round(max(his), 4))
