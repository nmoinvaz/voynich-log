"""T656: the planted texts of controls 2 and 4 in the shared format. Seed 0 of each is saved as .lines.jsonl;
generated_<control>.json holds the SHA-256 of all 20. Seed 0 is rescored to check it matches the stored control.
Usage: python -I -B t656_texts.py SCRIPTS DATA MAP_REPO T457_OUT OUTDIR"""
import json, sys
from pathlib import Path
SCRIPTS, DATA, REPO, _, OUT = map(Path, sys.argv[1:6])
sys.path.insert(0, str(SCRIPTS))
import numpy as np  # noqa: E402
import t457_topics as T  # noqa: E402
import t656_vocab as V  # noqa: E402

P = V.Pages(DATA, REPO, "ZL")
k = P.kinds()
JOBS = {"c2": (P.labels["section"], np.union1d(P.i[k["S"]], P.j[k["S"]]), 100),
        "c4": (P.labels["hand"], range(len(P.pages)), 400)}
for name, (groups, targets, base) in JOBS.items():
    shas = {}
    for seed in range(20):
        words = V.plant(P, P.words, groups, targets, np.random.default_rng(base + seed))
        text = T.jsonl(V.lines(P, words))
        shas[f"seed {seed}"] = T.sha(text)
        if seed == 0:
            (OUT / f"{name}_seed00.lines.jsonl").write_text(text)
            got = V.means(P, V.cosines(words))
            stored = json.loads((OUT / "controls" / f"{name}_00.json").read_text())["means"]
            assert all(abs(got[x] - stored[x]) <= 1e-5 * abs(stored[x]) for x in V.KINDS), (got, stored)
    V.save(OUT / f"generated_{name}.json", {"pages": P.pages, "sha256 of .lines.jsonl": shas})
    print(name, "seed 0 matches the stored control")
