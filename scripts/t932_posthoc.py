"""T932, post hoc, controls only: how often does one order-1 chain text fail the chain gate?
Usage: t932_posthoc.py DL OUTDIR"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t932_run import NWORDS, bible_tokens, chain, nrng, points, prand, redraw, slope, write

NTEXT, MARGINS = 100, {3: 1877, 4: 287, 5: 13}

dl, out = sys.argv[1], Path(sys.argv[2])
latin = [tuple(x) for x in bible_tokens(dl, "Latin")[0][:NWORDS]]
rows = [["text", "b", "se", "natural_like", "off_natural"]]
for i in range(NTEXT):
    x, y, _ = points(chain(latin, 1, NWORDS, prand(f"posthoc:chain1:{i}")))
    b, se = slope(x, y)
    nat, off = redraw(x, y, MARGINS, nrng(f"posthoc:redraw:{i}"))
    rows.append([i, f"{b:.5f}", f"{se:.5f}", f"{nat:.4f}", f"{off:.4f}"])
write(out / "posthoc.csv", rows)
r = np.array([[float(v) for v in row[1:]] for row in rows[1:]])
print(f"b mean {r[:, 0].mean():+.4f} sd {r[:, 0].std():.4f} [{r[:, 0].min():+.4f}, {r[:, 0].max():+.4f}]; "
      f"natural-like mean {r[:, 2].mean():.4f}; texts above .10: {(r[:, 2] > .10).sum()} of {NTEXT}")
