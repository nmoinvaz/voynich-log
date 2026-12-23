"""T1705: with the word held fixed, do run lengths lean apart between a page's paragraphs?

Method: results/t1705/plan.md. Paragraphs, strata, gates and score are T1671's, the unplanted arm is
T1678's and the run-length twins are T1679's. All are imported unedited.

Usage: t1705.py check | cells|forecast|power|control|score FILE DL [--out DIR]
"""
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402
import t1663  # noqa: E402
import t1671  # noqa: E402
import t1678  # noqa: E402

OUT = ROOT / "results" / "t1705"
SHA = {
    "scripts/t1600.py": "d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237",
    "scripts/t1663.py": "ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137",
    "scripts/t1671.py": "41826da362bdc7943335944f062c281fbc012782da8200cae84f7ac4720db0c9",
    "scripts/t1678.py": "5b1e0938d7746074c3b2d0e34f1cdae48e82d83c7eb88811ed916d5aa5032d15",
    "scripts/t442_ivtff.py": "0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4",
    "scripts/t442_load.py": "06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339",
    "results/t442/t442b_tables.json": "688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f",
    "results/t1705/t1639_pairs.md": "c22b414953c67770a0806f0d3918ec9fdd47e8c6539683c5f8999442ee2a315e",
}
CLASSES = ("e", "i")
DROPPED = ("aiiin", "aiin")  # aiin is also the longer side of aiin / ain
MIN_V, SHIFT = Fraction(1, 2), 0.6
NULL_SEED, FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED = 1705, 17051, 17052, 17053
POWER_SHIFTS = [step / 100 for step in range(65, 305, 5)]
BASE_DESIGN = t1671.design_of


def checked(name):
    path = ROOT / name
    if t1663.sha(path) != SHA[name]:
        raise SystemExit(f"{name}: unexpected SHA-256")
    return path


def twin_lists(name):
    """class -> [(longer, shorter, longer tokens, shorter tokens)] from T1639's pairs.md."""
    out, file, cls = {}, None, None
    for line in checked("results/t1705/t1639_pairs.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            file = line[3:]
        elif line.startswith("### "):
            cls = line[4]
        elif file == name and line.startswith("| `"):
            a, b, na, nb = (cell.strip().strip("`") for cell in line.strip("|").split("|"))
            out.setdefault(cls, []).append((a, b, int(na), int(nb)))
    return out


def twin_index(lists):
    """word -> [(class, twin number, 1 for the longer form)]."""
    index = {}
    for cls in CLASSES:
        pairs = [(a, b) for a, b, _, _ in lists[cls] if (a, b) != DROPPED]
        for number, (a, b) in enumerate(pairs):
            for word, label in ((a, 1), (b, 0)):
                if word in index:
                    raise ValueError(f"{word} is in two twins")
                index[word] = [(cls, number, label)]
    return index


def design_of(dl, name):
    lists = twin_lists(name)
    pages = t1663.read_pages(dl, name)
    counts = t1600.mid_counts([line for _, _, lines in pages for line in lines])
    for rows in lists.values():
        for a, b, na, nb in rows:
            if (counts[a], counts[b]) != (na, nb):
                raise ValueError(f"{name}: {a}/{b} counts differ from T1639's")
    index = twin_index(lists)
    t1663.twin_index = lambda: index
    return BASE_DESIGN(dl, name)


def configure():
    """Point the imported functions at this task's classes, floor, plant, seeds and twins."""
    for name in SHA:
        checked(name)
    t1663.GLYPHS = CLASSES
    t1663.MIN_V, t1663.SHIFT = MIN_V, SHIFT
    t1663.NULL_SEED = t1671.NULL_SEED = NULL_SEED
    t1671.FORECAST_SEED, t1671.CONTROL_SEED = FORECAST_SEED, CONTROL_SEED
    t1678.NULL_ARM_SEED = NULL_ARM_SEED
    t1671.design_of = design_of


def run_power(dl, name, out):
    """The smallest plant on the grid that would pass a failed forecast."""
    forecast = t1671.load_json(out, f"forecast_{name}.json")
    if forecast["pass"]:
        raise SystemExit(f"{name}: the forecast passed, so no larger plant is sought")
    design = t1671.committed_design(dl, name, out)
    groups = t1671.subsets(design)
    tried, found = [], None
    for shift in POWER_SHIFTS:
        t1663.SHIFT = shift
        values = t1671.planted_values(design, groups, FORECAST_SEED, t1671.COPIES)
        above = sum(v > forecast["null_q99"] for v in values)
        tried.append([shift, above])
        if above >= t1671.NEED_COPIES:
            found = shift
            break
    t1663.SHIFT = SHIFT
    t1671.dump(out, f"power_{name}.json", {"tried": tried, "passing_shift": found, "need": t1671.NEED_COPIES})


def run_score(dl, name, out):
    """T1671's score, and the pooled null as a histogram for the graph."""
    kept, base = {}, t1663.null_values

    def keep(design, groups):
        kept.update(base(design, groups))
        return kept

    t1663.null_values = keep
    try:
        t1671.run_score(dl, name, out)
    finally:
        t1663.null_values = base
    values = kept["all"]
    width = (values[-1] - values[0]) / 60
    bins = [0] * 60
    for v in values:
        bins[min(59, int((v - values[0]) / width))] += 1
    t1671.dump(out, f"null_histogram_{name}.json", {"low": values[0], "width": width, "counts": bins})


def check():
    t1678.check()
    configure()
    for name in ("IT2a", "GC2a"):
        lists = twin_lists(name)
        assert [len(lists["e"]), len(lists["i"])] == [12, 9]
        index = twin_index(lists)
        assert len(index) == 2 * (12 + 8) and "aiiin" not in index
        assert index["aiin"][0][::2] == ("i", 1) and index["ain"][0][::2] == ("i", 0)
        assert index["cheedy"][0][::2] == ("e", 1) and index["chedy"][0][::2] == ("e", 0)
    paras = [("a", 1, {"L": "A"}, []), ("a", 2, {"L": "B"}, [])]
    stream = [(u, "e", ("A", "e", 0, 0, "a"), int(i < ones))
              for u, ones in ((0, 3), (1, 1)) for i in range(4)]
    design = t1671.build(paras, iter(stream))
    assert design["V"] == [4 / 7, 4 / 7] and design["observed"][:2] == [3, 1]
    assert sorted(t1671.subsets(design)) == ["all", "language A", "language B", "pair e",
                                             "paragraph first", "paragraph later"]
    rng = random.Random(1)
    assert all(sum(t1663.planted(design, rng)[:2]) == 4 for _ in range(200))
    assert t1663.NULL_SEED == 1705 and t1671.CONTROL_SEED == 17052 and t1678.NULL_ARM_SEED == 17053
    assert POWER_SHIFTS[0] == .65 and POWER_SHIFTS[-1] == 3.0
    print("t1705 check passed")


def main():
    args = sys.argv[1:]
    out = OUT
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    configure()
    phase, name, dl = args
    {"cells": t1671.run_cells, "forecast": t1671.run_forecast, "power": run_power,
     "control": t1678.run_control, "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()
