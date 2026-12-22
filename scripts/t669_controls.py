"""T669 control 3: 200 new label permutations of the real ZL pages, for S-H and S-X. Plan: results/t669/plan.md.
Labeling k draws from numpy.random.default_rng([k, n]): n = 1 section labeling, 2 hand labeling, 3 section null, 4 hand null.
Usage: python -I -B t669_controls.py SCRIPTS DATA MAP_REPO T457_OUT OUTDIR FIRST LAST
Writes OUTDIR/controls/c3_<k>.json for k in FIRST..LAST."""
import json, sys
from pathlib import Path
SCRIPTS, DATA, REPO, _, OUT = map(Path, sys.argv[1:6])
FIRST, LAST = int(sys.argv[6]), int(sys.argv[7])
sys.path.insert(0, str(SCRIPTS))
import numpy as np  # noqa: E402
import t656_vocab as V  # noqa: E402

DRAWS = 10_000
assert 1000 <= FIRST <= LAST <= 1199
(OUT / "controls").mkdir(parents=True, exist_ok=True)
P = V.Pages(DATA, REPO, "ZL")
C = V.cosines(P.words)
within = {w: V.codes(list(zip(P.labels[w], P.labels["language"], P.labels["tercile"]))) for w in ("hand", "section")}
for k in range(FIRST, LAST + 1):
    fake_s = V.shuffles(P.code["section"], within["hand"], 1, np.random.default_rng([k, 1]))[0]
    fake_h = V.shuffles(P.code["hand"], within["section"], 1, np.random.default_rng([k, 2]))[0]
    r = {"labeling": k, "pages relabeled": {"section": int((fake_s != P.code["section"]).sum()), "hand": int((fake_h != P.code["hand"]).sum())}}
    r["S-H"] = V.null(P, C, "section", DRAWS, [k, 3], labels={"section": fake_s})["S-H"]
    r["S-X"] = V.null(P, C, "hand", DRAWS, [k, 4], labels={"hand": fake_h})["S-X"]
    r["p < .05"] = {t: r[t]["p"] < .05 for t in ("S-H", "S-X")}
    V.save(OUT / "controls" / f"c3_{k}.json", r)
    print(k, r["S-H"]["p"], r["S-X"]["p"], flush=True)
