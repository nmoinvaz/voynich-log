"""Exploratory, after results were seen: can any mix of the other choices give the logged
shares when "middle" leaves out first words? Usage: t1425_explore.py IVTFF"""
import itertools, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1425_reviewed import LOGGED, lines, measure  # noqa: E402

GRID = dict(braces=["delete", "keep"], unit=["glyph", "eva"], tilde=["join", "split"],
            odd=["drop", "keep"], cap=[12, 99])

if __name__ == "__main__":
    print(",".join(GRID) + ",share_A,share_B,both_match")
    for values in itertools.product(*GRID.values()):
        c = {**LOGGED, **dict(zip(GRID, values)), "pos": "last-vs-middle"}
        data = list(lines(sys.argv[1], c))
        a, b = (f"{measure([w for g, w in data if g == x], c)['share']:.2f}" for x in "AB")
        print(",".join(map(str, values)) + f",{a},{b},{a == '0.08' and b == '0.14'}")
