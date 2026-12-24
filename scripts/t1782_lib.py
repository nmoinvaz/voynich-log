"""T1782: T1781 with pick seeds 1786 to 1790 and a control bar against raw Latin; see results/t1782/plan.md."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1781_lib as C  # noqa: E402

MARGIN = .3
C.PICKS = (1786, 1787, 1788, 1789, 1790)
C.OUT = C.T.ROOT / "results/t1782"
_write = C.write


def above_one(languages):
    g = [v["median"] for v in languages.values() if v["deciding"] and v["median"] is not None]
    return sum(x > 1 for x in g), len(g)


def write(name, data, md):
    md[0] = md[0].replace("# T1781", "# T1782")  # in place, so the step's printout matches the file
    if name == "score":
        n, of = above_one(data["languages"])
        data = dict(data, deciding_above_one=n)
        md.insert(3, f"Deciding languages with median G above 1: {n} of {of} (not deciding).\n")
    _write(name, data, md)


C.write = write


def planted_ok(planted, raw):
    return planted is not None and raw is not None and planted - raw >= MARGIN


def self_test():
    assert planted_ok(1.2, .66) and not planted_ok(.95, .66) and not planted_ok(None, .66)
    cells = [(True, 1.1), (True, .9), (True, None), (False, 1.5), (True, 1.0)]
    assert above_one({i: dict(deciding=d, median=g) for i, (d, g) in enumerate(cells)}) == (1, 3)
