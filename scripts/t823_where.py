"""T823, after the score: the length tie on other pairs of the same B lines. Not part of the rule.

Usage: t823_where.py IVTFF_DIR OUTDIR
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t
import t823_reset as r

SETS = {"mid-line": lambda k, size: 2 <= k <= size - 3,
        "the pair before the last": lambda k, size: 2 <= k == size - 3,
        "penultimate and last, all lines": lambda k, size: 1 <= k == size - 2}

result = {}
for reading in t.FILES:
    pages = r.read(r.lines_of(Path(sys.argv[1]), reading), "B")
    view = r.View(pages, "line break")
    words = [(p, n, k) for p, rows in enumerate(pages) for n, row in enumerate(rows)
             for k, word in enumerate(row["words"]) if r.readable(word)]
    slot = {place: i for i, place in enumerate(words)}
    shuffles = view.shuffles(r.stream("where", reading), r.DRAWS)
    for label, keep in SETS.items():
        pairs = [(i, slot[p, n, k + 1]) for (p, n, k), i in slot.items()
                 if (p, n, k + 1) in slot and keep(k, len(pages[p][n]["words"]))
                 and r.tied(pages[p][n]["words"], k, k + 1)]
        view.triples = np.array([(a, b, a) for a, b in pairs]).T  # only W is read
        got = r.test(view, view.length, shuffles)
        result[f"{reading}, {label}"] = {"pairs": len(pairs), "r": got["W"], "p": got["pW"]}
print(json.dumps(result, indent=1))
t.save(Path(sys.argv[2]), "where", result)
