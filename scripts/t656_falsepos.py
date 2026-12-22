"""T656, exploratory (written after control 3 failed on H-U with 3 of 20): is the hand null's false-positive rate
right? Many more fake hand labelings, each drawn from the null's own stratified permutation, with fewer draws each.
Usage: python -I -B t656_falsepos.py SCRIPTS DATA MAP_REPO T457_OUT OUTDIR FIRST LAST  (labelings FIRST..LAST)"""
import sys
from pathlib import Path
SCRIPTS, DATA, REPO, _, OUT = map(Path, sys.argv[1:6])
FIRST, LAST = int(sys.argv[6]), int(sys.argv[7])
sys.path.insert(0, str(SCRIPTS))
import numpy as np  # noqa: E402
import t656_vocab as V  # noqa: E402

DRAWS = 500
P = V.Pages(DATA, REPO, "ZL")
C = V.cosines(P.words)
strata = V.codes(list(zip(P.labels["section"], P.labels["language"], P.labels["tercile"])))
out = {"draws": DRAWS, "labelings": [FIRST, LAST], "p": {"S-X": [], "H-U": []}}
for k in range(FIRST, LAST + 1):
    fake = V.shuffles(P.code["hand"], strata, 1, np.random.default_rng(5000 + k))[0]
    r = V.null(P, C, "hand", DRAWS, 6000 + k, labels={"hand": fake})
    for t in out["p"]:
        out["p"][t].append(r[t]["p"])
V.save(OUT / "controls" / f"falsepos_{FIRST:03d}-{LAST:03d}.json", out)
print({t: (np.array(v) < .05).mean() for t, v in out["p"].items()})
