"""Drift (rho, p) of every T450 text under one Python hash seed. Writes CSV rows to stdout.
Usage: PYTHONHASHSEED=n python3.14 -P -s -B t1137_hashseed.py   (from the repo root)"""
import os, sys
from pathlib import Path
repo, dl = Path.home() / "Source/voynich-research", Path.home() / "Source/voynich-log/dl"
sys.argv += [str(repo), str(dl / "bible"), "unused", str(dl)]
sys.path.insert(0, str(Path(__file__).parent))
import t450_lull as T  # noqa: E402

T.mx.setup(str(repo), str(dl))
S = T.streams(dl, repo)
for L in "AB":
    V = T.SC.structure(L); sk = T.SC.skeleton(V); vm = T.SC.mean_len(T.SC.words(V))
    texts = {"Voynich": V}
    for name, s in S.items():
        off = 30000 if L == "B" and len(s) > 200000 else 0
        texts[name] = T.SC.wrap_into(s[off:], sk, T.SC.mean_len(s[:20000]) / vm)
    for name, t in texts.items():
        rho, p = T.SC.drift(T.SC.equal_pages(t))
        print(f"{os.environ['PYTHONHASHSEED']},{L},{name},{rho!r},{p!r}", flush=True)
