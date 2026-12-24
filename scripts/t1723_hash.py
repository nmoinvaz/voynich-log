"""Drift, the one value that depends on set order, for every grid text under the current hash seed.
Usage: PYTHONHASHSEED=n t1723_hash.py DATA_REPO OUT.json"""
import json, random, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1723_recount as R  # noqa: E402

V = {L: R.load(Path(sys.argv[1]) / "voynich_20261028/data/ZL3b-n.txt", L) for L in "AB"}
tabs = {L: R.sheet(R.words_of(V[L])) for L in "AB"}
links = R.junction(tabs); after, two, _, _ = R.charts(tabs)
out = {}
for L in "AB":
    sk = R.skeleton(V[L]); n = sum(c for pg in sk for c, _ in pg)
    for k in R.KS:
        cells = []
        for seed in R.SEEDS[L]:
            a = (links[L], R.on_sheet(tabs[L], after), R.on_sheet(tabs[L], two), k, R.J[L])
            scale = R.mean_len(R.walk(tabs[L], n, seed, *a)[0][:20000]) / R.mean_len(R.words_of(V[L]))
            ws, starts, _ = R.walk(tabs[L], n, seed, *a, sk, scale)
            cells.append(R.drift(R.lay(ws, sk, starts)))
        out[f"{L} {k:g}"] = cells
        print(L, k, flush=True)
# how many page-pair distances in one generated text are equal but for rounding
rnd = random.Random(5)
C = [Counter(rnd.sample(p, 80)) for p in R.page_words(R.lay(ws, sk, starts)) if len(p) >= 80]
d = sorted(R.js(C[i], C[j]) for i in range(len(C)) for j in range(i + 1, len(C)))
out["ties"] = dict(pairs=len(d), near_equal=sum(b - a < 1e-12 for a, b in zip(d, d[1:])))
Path(sys.argv[2]).write_text(json.dumps(out))
