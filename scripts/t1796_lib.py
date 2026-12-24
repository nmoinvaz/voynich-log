"""T1796 grid and verdict; see results/t1796/plan.md."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1787_lib as T  # noqa: E402
import uneven_spelling_forecast as F  # noqa: E402

OUT = T.ROOT / "results/t1796"
GRID, TRUE = F.GRID, F.TRUE


def label(p, n):
    return f"p {p} n {n}"


def verdict(a, b):
    """a, b: the matching (language, p, n) triples of IT2a A and B."""
    if {x[0] for x in a} & {x[0] for x in b}: return "supported"
    if not a and not b: return "refuted"
    return "undecided"


def write(name, data, md):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_bytes((json.dumps(data, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))
    (OUT / f"{name}.md").write_bytes(("\n".join(md) + "\n").encode("utf-8"))


def self_test():
    assert GRID == [(p, n) for p in (.5, .7, .9) for n in (2, 3, 4, 6)] and TRUE == (.7, 4)
    lines = [[("a",), ("b",), ("a",)]] * 400
    assert F.uneven(lines, 1, 4, 1)["types"] == 2
    assert F.uneven(lines, 0, 2, 1)["types"] == 2
    assert F.uneven(lines, .5, 4, 1)["types"] == 8 and F.uneven(lines, .5, 4, 1) == F.uneven(lines, .5, 4, 1)
    assert verdict([("x", .5, 2)], [("x", .9, 6)]) == "supported"
    assert verdict([("x", .5, 2)], [("y", .5, 2)]) == "undecided"
    assert verdict([("x", .5, 2)], []) == verdict([], [("x", .5, 2)]) == "undecided"
    assert verdict([], []) == "refuted"
