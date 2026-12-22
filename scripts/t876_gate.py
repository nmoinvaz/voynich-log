"""Use the same exact test with both final words removed."""
from pathlib import Path
from itertools import permutations, product
from collections import Counter
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t874_gate as base

FROZEN = {"ZL3b":"135c2ae6a822965ee1b19afebb4979384f6d11232d2ad336b1d94d60ecdf8349",
          "IT2a":"c2578623a07c298612579d912a7ed86e1d516a1469515a83eb34a6b6581ae589"}
original_interior = base.interior
original_fixture = base.fixture
original_random = base.Random


def interior(tokens):
    if len(tokens) < 5:
        return ()
    return original_interior(tokens)[:-1]


def fixture():
    saved = base.interior
    base.interior = original_interior
    original_fixture()
    base.interior = saved
    for sep in (".", ",", "<->", "<~>"):
        words = base.iv.tokens("am.b"+sep+"cm.dd.em")[0]
        got = original_interior(words) if "--mutate=offset" in sys.argv else interior(words)
        base.require(got == ["b", "cm"], "third slot and endpoints")
    for text in ("a.b.c.d", "?.a.b.c.d", "am.b.c.?.d", "a.b.c.d.?"):
        base.require(not interior(base.iv.tokens(text)[0]), "length or unreadable")
    items = [(("f1r", i), interior(base.iv.tokens(line)[0]))
             for i, line in enumerate(("am.b.cm.d.em", "am.b.c.d.em", "a.bm.cm.dm.d.e"))]
    w = base.distribution(base.margins(items))
    if "--mutate=raw" in sys.argv:
        base.require(w == [0, 6, 6], "toy weights")
    brute = Counter(sum(line[-1].endswith("m") for line in perm)
                    for perm in product(*(permutations(words) for _, words in items)))
    base.require(set(brute) == {1, 2} and len(w) == 3 and
                 all(v*sum(brute.values()) == brute[i]*sum(w) for i,v in enumerate(w)),
                 "exhaustive probabilities")


def configure():
    # Keep all changes in the current process. The imported sources stay untouched.
    base.OUT = HERE.parent/"results/t876"
    base.FROZEN = FROZEN
    base.interior = interior
    base.Random = lambda _: original_random(876)
    base.fixture = fixture


if __name__ == "__main__":
    configure()
    if not base.gate():
        raise SystemExit(2)
