import sys, numpy as np
sys.path.insert(0, sys.argv[1]); from t879_pilot_dec import *
import t879_pilot_dec as dec; dec.GENERIC = True; T.DL = "/Users/nathan/Source/voynich-log/dl"
items = sorted(B.stretch_list(T.DL), key=lambda t: (t[0], t[1], t[2])); import random
pick = random.Random(7).sample(range(len(items)), 24); k, n = int(sys.argv[2]), int(sys.argv[3]); rows = []
for j in sorted(pick):
    if j % n != k: continue
    lang, size, i, ws, st = items[j]; c = T.Cell(T.pagify(T.bible_lines(ws, st))); A = Arm(c); rng = T.nrng(f"p8:{lang}{size}{i}")
    nl = A.null_n(rng, 1000); d_full = c.delta(c.z); dn = A.delta_n(c.z, A.t); dj, cls = A.jstats(c.z, A.t); nz, _ = A.j_null_sd(c.z, cls, rng, 200)
    nlag = A.lag_null(rng, 500); dl = A.lag_delta(c.z)
    print(f"{lang:10s} {size} {i} full {d_full:+.3f} armN {dn:+.3f} (sd {nl.std():.4f}) armJ {dj:+.3f} (sd {nz.std():.4f}) lag2-5 {dl:+.3f} (sd {nlag.std():.4f}) near share null {A.nEN/len(A.a):.3f}", flush=True)
