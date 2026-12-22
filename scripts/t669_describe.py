"""T669, exploratory and descriptive (written after the score): raw S and H means by hand, with page lengths, from the
same ZL cosines. No new null is run. Usage: python -I -B t669_describe.py SCRIPTS DATA MAP_REPO T457_OUT OUTDIR"""
import sys
from pathlib import Path
SCRIPTS, DATA, REPO, _, OUT = map(Path, sys.argv[1:6])
sys.path.insert(0, str(SCRIPTS))
import numpy as np  # noqa: E402
import t656_vocab as V  # noqa: E402

P = V.Pages(DATA, REPO, "ZL")
C = V.cosines(P.words)
c, k = C[P.i, P.j], P.kinds()
hand = np.array(P.labels["hand"])[P.i]
size = np.sqrt(P.size[P.i] * P.size[P.j])
out = {}
for h in sorted(set(hand)):
    row = {}
    for kind in ("S", "H"):
        m = k[kind] & (hand == h)
        row[kind] = {"pairs": int(m.sum()), "mean": float(c[m].mean()) if m.any() else None,
                     "geometric mean words per page": float(size[m].mean()) if m.any() else None}
    out[f"hand {h}"] = row
    print(h, row)
V.save(OUT / "describe.json", out)
