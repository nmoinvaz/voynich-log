"""Exploratory, after the results: match the reviewed code exactly, then vary its draw seed."""
import os
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mx  # noqa: E402
import t362_square as Q  # noqa: E402
import t368_agreement as T  # noqa: E402
import t1318_recount as blind  # noqa: E402
import t1318_reviewed as mine  # noqa: E402

repo = Path("~/Source/voynich-research").expanduser()
mx.setup(str(repo), str(Path("~/Source/voynich-log/dl").expanduser()))
T.PAGE = True
data = mine.parse(True, True, False)
for layout in "AB":
    units = Q.layout_units(repo, layout)
    theirs = [(u["page"], l) for u in units for l in u["lines"]]
    print(layout, "lines equal", theirs == data[layout])
    words = [w for _, ws in data[layout] for w in ws]
    sp, rows, cols = Q.symbols(units)[:3]
    a = mine.hard_split(words)
    same = all(a[w] == (".".join(sp[w][0]) if sp[w][0] in set(rows) else "OTHER",
                        ".".join(sp[w][1]) if sp[w][1] in set(cols) else ("EMPTY" if not sp[w][1] else "OTHER")) for w in set(words))
    print(layout, "split equal", same)
    for draws, seeds in ((20, 200), (2000, 1)):
        Q.NPERM = draws
        got = [T.ee(units, random.Random(n))[0] for n in range(seeds)]
        filed = {"A": .049, "B": .048}[layout]
        hits = Counter(f"{r:.3f}" for r in got)
        print(f"{layout} page draws {draws} seeds {seeds} mean {sum(got) / seeds:.5f} min {min(got):.5f} "
              f"max {max(got):.5f} share printing {filed} {hits[f'{filed:.3f}'] / seeds:.3f}")
    sys.stdout.flush()
