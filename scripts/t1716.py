"""T1716: do the twins of one glyph pair lean together against a null that keeps each twin's own page lean?

Method: results/t1716/plan.md. T1663's twins and strata; T1696's cells, z and plants; T1712's null and
gates. All imported unedited.

Usage: t1716.py check | cells|calibration|forecast|control|score|size FILE DL [--out DIR]
"""
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1696  # noqa: E402
import t1712  # noqa: E402

SHA = {
    "scripts/t1663.py": "ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137",
    "scripts/t1696.py": "2fd19feb3fc109669358e652b5eaddcf0c568fed9a869760475a0dad35207f9a",
    "scripts/t1712.py": "815e60029de475514b891e3df763fa2d6f43769e88e48794ec58e8db010ac9b9",
    "scripts/t1600.py": "d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237",
    "scripts/t442_ivtff.py": "0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4",
    "scripts/t442_load.py": "06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339",
    "results/t442/t442b_tables.json": "688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f",
    "results/t1663/cells_IT2a.json": "978abbee93423f0b8ad2557516f7f5504220e5ce807e11691a347ec5baef3fd5",
    "results/t1663/cells_GC2a.json": "e4ac123692268b8d0c5a7d0d5789c81823727dc87ae8aeaddcea35d93b30c6d9",
}
PAIRS = t1663.GLYPHS
MIN_V = 1
T1663_MIN_V = t1663.MIN_V
SEEDS = {"NULL_SEED": 1716, "CALIBRATION_SEED": 17161, "FORECAST_SEED": 17162,
         "CONTROL_SEED": 17163, "SIZE_SEED": 17164}
OUT = ROOT / "results" / "t1716"


def setup():
    """Check the inputs and point T1696's and T1712's functions at the glyph pairs and this task's seeds."""
    for name, digest in SHA.items():
        if t1663.sha(ROOT / name) != digest:
            raise SystemExit(f"{name}: unexpected SHA-256")
    patch()


def patch():
    t1696.CLASSES = PAIRS
    t1696.MIN_V = MIN_V
    for name, seed in SEEDS.items():
        setattr(t1712, name, seed)
    t1712.committed_design = committed_design


def cells_of(pages, index, words):
    """One cell per page, pair and twin. `t1663.build` reads its floor and pair order from globals."""
    units = [(pair, k) for pair in PAIRS for k in range(len(words[pair]))]
    stream = [(page, (pair, key[-2]), key, label)
              for page, pair, key, label in t1663.tokens(pages, index)]
    t1663.MIN_V = MIN_V
    design = t1696.build(pages, stream, units)
    design["words"] = words
    return design


def design_of(dl, name):
    t1663.GLYPHS, t1663.MIN_V = PAIRS, T1663_MIN_V
    base = t1663.design_of(dl, name)
    stored = t1663.load_json(ROOT / "results" / "t1663", f"cells_{name}.json")
    if {k: v for k, v in stored.items() if k != "overlap"} != t1663.cells_record(base):
        raise ValueError("T1663's committed cells are not reproduced")
    index = t1663.twin_index()
    words = {pair: {} for pair in PAIRS}
    for word, entries in index.items():
        for pair, number, label in entries:
            words[pair].setdefault(number, [None, None])[1 - label] = word
    words = {pair: [tuple(rows[k]) for k in range(len(rows))] for pair, rows in words.items()}
    design = cells_of(t1663.read_pages(dl, name), index, words)
    if [s[1:] for s in design["strata"]] != [s[1:] for s in base["strata"]]:
        raise ValueError("strata differ from T1663's")
    return design


def cells_record(design):
    """Counts and V only: no E, K or O."""
    record = t1696.cells_record(design)
    rows = record.pop("page_classes")
    for row in rows:
        row["pair"] = row.pop("class")
        for twin in row["twins"]:
            twin["A"], twin["B"] = twin.pop("longer"), twin.pop("shorter")
    record["page_pairs"] = rows
    for key in ("units_with_two_twins", "products"):
        record[key] = renamed(record[key])
    return record


def renamed(groups):
    return {k.replace("class", "pair"): v for k, v in groups.items()}


def committed_design(dl, name):
    design = design_of(dl, name)
    if t1663.load_json(OUT, f"cells_{name}.json") != cells_record(design):
        raise ValueError("cells differ from the committed file")
    return design


def run_cells(dl, name, out):
    t1696.dump(out, f"cells_{name}.json", cells_record(design_of(dl, name)))


def scored(design, fields):
    """Score record of one design; `fields` is page number -> header fields."""
    grouped = t1696.groups(design)
    if not grouped.get("all"):
        return {"verdict": "undecided"}
    result = t1712.judged(design, t1712.blocks(design))
    z = t1696.z_scores(design, design["observed"])
    pooled = t1696.products(grouped["all"])
    direct = math.fsum(z[i] * z[j] for ids in grouped["all"] for n, i in enumerate(ids)
                       for j in ids[n + 1:]) / pooled
    if abs(direct - result["all"]["observed"]) > 1e-9:
        raise ValueError("the observed statistic differs from the pair-by-pair sum")
    by_section = t1712.blocks(design, lambda c: (fields[c["page"]].get("I", "?"), fields[c["page"]].get("H", "?")))
    p = result["all"]["p"]
    return {"groups": renamed(result), "products": pooled,
            "verdict": "supported" if p < t1712.ALPHA else "refuted" if p > t1712.BETA else "mixed",
            "not_deciding": {"permuted_within_section_hand": renamed(t1712.judged(design, by_section))}}


def run_score(dl, name, out):
    t1712.require(out, "control", name)
    design = committed_design(dl, name)
    fields = {page: f for page, f, _ in t1663.read_pages(dl, name)}
    t1696.dump(out, f"score_{name}.json", scored(design, fields))


def check():
    t1712.check()
    patch()
    words = {pair: [(f"{pair}{k}a", f"{pair}{k}b") for k in range(3)] for pair in PAIRS}
    index = {word: [(pair, k, int(side == 0))]
             for pair in PAIRS for k, two in enumerate(words[pair]) for side, word in enumerate(two)}
    rng = random.Random(6)
    line = [w for w in index for _ in range(2)]
    pages = []
    for p in range(40):
        lines = []
        for _ in range(3):
            rng.shuffle(line)
            lines.append(("AB"[p % 2], "1", ["x", *line, "x"]))
        pages.append((str(p), {"L": "AB"[p % 2], "I": "H", "H": "1"}, lines))
    design = cells_of(pages, index, words)
    assert design["units"] == [(pair, k) for pair in PAIRS for k in range(3)]
    grouped = t1696.groups(design)
    assert sorted(grouped)[1:4] == ["class ch", "class ch language A", "class ch language B"], sorted(grouped)
    assert all(len({design["cells"][i]["pair"][0] for i in ids}) == 1 for ids in grouped["all"])
    assert len(t1712.blocks(design)) == 18
    record = cells_record(design)
    assert record["page_pairs"][0]["twins"][0]["A"] == "ch0a" and "pair o" in record["products"]
    fields = {page: f for page, f, _ in pages}
    for leans, supported in ((t1696.coin_leans, True), (t1696.independent_leans, False)):
        rng = random.Random(7)
        design["observed"] = t1696.planted(design, rng, leans(design, rng, 1.0))
        got = scored(design, fields)
        assert (got["verdict"] == "supported") is supported, got["groups"]["all"]
    rows = t1712.arm(design, SEEDS["CONTROL_SEED"], 3, t1696.coin_leans)
    assert all(p < t1712.ALPHA for _, p in rows), rows
    print("t1716 check passed")


def main():
    args = sys.argv[1:]
    out = OUT
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    setup()
    {"cells": run_cells, "calibration": t1712.run_calibration, "forecast": t1712.run_forecast,
     "control": t1712.run_control, "score": run_score, "size": t1712.run_size}[phase](dl, name, out)


if __name__ == "__main__":
    main()
