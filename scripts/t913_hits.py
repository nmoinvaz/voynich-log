"""T913, after the failed gate: look-alike hits on the gate's line-shuffled copies.
Usage: t913_hits.py DATA
"""
import sys
from pathlib import Path
import numpy as np
import t913_above as t

rows = []
for reading in t.READINGS:
    text = t.Text(t.load(Path(sys.argv[1]).expanduser(), reading))
    pages = [t.Page(text, lines) for _, _, lines in text.pages]
    g = t.generator(f"gate:{reading}:copies")
    found = []
    for _ in range(t.TRIALS):
        stats = [p.stats(o) for p, o in zip(pages, t.shuffled(pages, g))]
        found.append(np.sum(stats, 0, np.float64))
    above, _, below, _ = np.mean(found, 0)
    rows.append(dict(reading=reading, copies=t.TRIALS, hits_above=f"{above:.1f}",
                     hits_below=f"{below:.1f}"))
t.write("hits.csv", rows)
