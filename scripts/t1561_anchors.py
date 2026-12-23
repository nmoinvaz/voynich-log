"""T1561: search the plan's loader grid for the anchors."""
import itertools
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1561_load as L

GRID = {"brace": ["keep", "delete"], "comma": ["split", "join"],
        "q": ["glyph", "dropword", "dropchar"], "ent": ["glyph", "drop"],
        "glyphs": ["bench", "plain"]}

print("primary", L.anchors(L.load()))
hands = Counter((p["hand"], p["quire"]) for p in L.load())
print("hand,quire", sorted(hands.items()))
rows = []
for values in itertools.product(*GRID.values()):
    conv = dict(zip(GRID, values))
    got = L.anchors(L.load(conv))
    miss = sum(got[k] != v for k, v in L.ANCHORS.items())
    changes = sum(conv[k] != L.PRIMARY[k] for k in conv)
    rows.append((miss, changes, abs(got["glyphs"] - 15105), values, got))
for miss, changes, _, values, got in sorted(rows)[:10]:
    print(miss, changes, dict(zip(GRID, values)), got)
