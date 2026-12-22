"""T918 post hoc, no verdict: r with only the count columns in the regression, so spelling is left in.
Usage: t918_posthoc.py DL REPO OUTDIR"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t918_run as R

dl, repo, out = map(Path, sys.argv[1:4])
R.spelled = lambda types: np.zeros((len(types), 0))
nat = {lang: R.bible_tokens(dl, lang)[0] for lang in R.B.NAT}
timm = [[x for line in t for x in line] for t in R.B.timm()]
naib = [x for line in R.B.naibbe(repo) for x in line]
rows = [["cell", "text", "n", "mean_r", "min_r", "max_r"]]
for c in R.cells(dl):
    N = sum(len(w) for _, w in c.pages)
    texts = {"Voynich": [c.real()],
             "shuffled": [R.shuffled(c.pages, R.prand(f"posthoc:{c.name}:{i}")) for i in range(200)],
             "Bible": [R.pour(w[int(f * len(w)):], c.pages) for w in nat.values() for f in (0, .4) if int(f * len(w)) + N <= len(w)],
             "Timm": [R.pour(w, c.pages) for w in timm if len(w) >= N],
             "Naibbe": [R.pour(naib[a:], c.pages) for a in range(0, len(naib) - N + 1, max(1, (len(naib) - N) // 8))]}
    for name, v in texts.items():
        r = [R.stat(p) for p in v]
        rows.append([c.name, name, len(r), f"{np.mean(r):.4f}", f"{min(r):.4f}", f"{max(r):.4f}"]); print(*rows[-1], sep=",", flush=True)
R.write(out / "posthoc.csv", rows)
