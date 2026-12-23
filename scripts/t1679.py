"""T1679: with the word held fixed, does each page lean to longer or shorter e and i runs?

Method: results/t1679/plan.md. Cells, z, null and plant are T1663's, imported unedited.

Usage: t1679.py check | cells|forecast|control|score FILE DL [--out DIR]
"""
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402
import t1663  # noqa: E402

TWINS = ROOT / "results" / "t1679" / "t1639_pairs.md"
T1663 = ROOT / "results" / "t1663"
SHA = {
    "scripts/t1663.py": "ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137",
    "results/t1679/t1639_pairs.md": "c22b414953c67770a0806f0d3918ec9fdd47e8c6539683c5f8999442ee2a315e",
    "results/t1663/score_IT2a.json": "1e3899d840ea2d613a237d8de73fb0fe86a695f9629b0494252235253e5e32a0",
    "results/t1663/score_GC2a.json": "4a6768f1bd1a32ac86573ed0aa35575157996785c75be6871e9cd628f2f74d3f",
    "results/t1663/cells_IT2a.json": "978abbee93423f0b8ad2557516f7f5504220e5ce807e11691a347ec5baef3fd5",
    "results/t1663/cells_GC2a.json": "e4ac123692268b8d0c5a7d0d5789c81823727dc87ae8aeaddcea35d93b30c6d9",
}
CLASSES = ("e", "i")
DROPPED = ("aiiin", "aiin")  # aiin is also the longer side of aiin / ain
NULL_SEED, FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED = 1679, 16791, 16792, 16793
SHIFT, MIN_V = 0.6, 1
BASE_SUBSETS, BASE_RECORD = t1663.subsets, t1663.cells_record


def checked(name):
    path = ROOT / name
    if t1663.sha(path) != SHA[name]:
        raise SystemExit(f"{name}: unexpected SHA-256")
    return path


def twin_lists(name):
    """class -> [(longer, shorter, longer tokens, shorter tokens)] from T1639's pairs.md."""
    out, file, cls = {}, None, None
    for line in checked("results/t1679/t1639_pairs.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            file = line[3:]
        elif line.startswith("### "):
            cls = line[4]
        elif file == name and line.startswith("| `"):
            a, b, na, nb = (cell.strip().strip("`") for cell in line.strip("|").split("|"))
            out.setdefault(cls, []).append((a, b, int(na), int(nb)))
    return out


def used(lists):
    return {cls: [(a, b) for a, b, _, _ in lists[cls] if (a, b) != DROPPED] for cls in CLASSES}


def twin_index(lists):
    """word -> [(class, twin number, 1 for the longer form)]."""
    index = {}
    for cls, pairs in used(lists).items():
        for number, (a, b) in enumerate(pairs):
            for word, label in ((a, 1), (b, 0)):
                if word in index:
                    raise ValueError(f"{word} is in two twins")
                index[word] = [(cls, number, label)]
    return index


def design_of(dl, name, section_hand=False):
    lists = twin_lists(name)
    pages = t1663.read_pages(dl, name)
    counts = t1600.mid_counts([line for _, _, lines in pages for line in lines])
    for rows in lists.values():
        for a, b, na, nb in rows:
            if (counts[a], counts[b]) != (na, nb):
                raise ValueError(f"{name}: {a}/{b} counts differ from T1639's")
    design = t1663.build(pages, t1663.tokens(pages, twin_index(lists), section_hand))
    design["twins"] = {cls: [list(p) for p in pairs] for cls, pairs in used(lists).items()}
    return design


def subsets(design):
    out = BASE_SUBSETS(design)
    cells = design["cells"]
    for cls in CLASSES:
        for lang in sorted({c["language"] for c in cells}):
            ids = [i for i, c in enumerate(cells) if c["pair"] == cls and c["language"] == lang]
            if ids:
                out[f"pair {cls} language {lang}"] = ids
    return out


def cells_record(design):
    return {**BASE_RECORD(design), "twins": design["twins"]}


def apply_rule():
    """Point T1663's functions at this task's classes, floor, plant, seeds and twins."""
    checked("scripts/t1663.py")
    t1663.GLYPHS = CLASSES
    t1663.MIN_V = MIN_V
    t1663.SHIFT = SHIFT
    t1663.NULL_SEED, t1663.FORECAST_SEED, t1663.CONTROL_SEED = NULL_SEED, FORECAST_SEED, CONTROL_SEED
    t1663.design_of = design_of
    t1663.subsets = subsets
    t1663.cells_record = cells_record


def run_cells(dl, name, out):
    t1663.dump(out, f"cells_{name}.json", cells_record(design_of(dl, name)))


def run_control(dl, name, out):
    t1663.run_control(dl, name, out)
    design = t1663.committed_design(dl, name, out)
    groups = subsets(design)
    q99 = t1663.load_json(out, f"forecast_{name}.json")["null_q99"]
    rng = random.Random(NULL_ARM_SEED)
    values = [t1663.statistics(design, groups, t1663.redeal(design, rng))["all"] for _ in range(t1663.DRAWS)]
    t1663.dump(out, f"null_arm_{name}.json",
               {"null_q99": q99, "draws": values, "above_q99": sum(v > q99 for v in values)})


def page_scores(cells, variances):
    """page -> (mean z squared, summed O - E over the root of summed V) of its cells."""
    rows = {}
    for c in cells:
        rows.setdefault(c["page"], []).append((c["z"], variances[c["page"], c["pair"]]))
    return {page: (math.fsum(z * z for z, _ in r) / len(r),
                   math.fsum(z * math.sqrt(v) for z, v in r) / math.sqrt(math.fsum(v for _, v in r)))
            for page, r in rows.items()}


def correlations(name, cells, design):
    """Spearman across pages of the run-length page score with T1663's, not deciding."""
    mine = {(c["page"], c["pair"]): c["V"] for c in design["cells"]}
    old = json.loads(checked(f"results/t1663/cells_{name}.json").read_text())["cells"]
    theirs = json.loads(checked(f"results/t1663/score_{name}.json").read_text())["cells"]
    base = page_scores(theirs, {(c["page"], c["pair"]): c["V"] for c in old})
    language = {c["page"]: c["language"] for c in design["cells"]}
    out = {}
    for cls in ("both", *CLASSES):
        runs = page_scores([c for c in cells if cls == "both" or c["pair"] == cls], mine)
        for lang in ("all", *sorted(set(language.values()))):
            pages = sorted(p for p in runs if p in base and lang in ("all", language[p]))
            if len(pages) < 3:
                continue
            out[f"{cls} {lang}"] = {
                "pages": len(pages),
                "mean_z2": t1663.spearman([runs[p][0] for p in pages], [base[p][0] for p in pages]),
                "signed": t1663.spearman([runs[p][1] for p in pages], [base[p][1] for p in pages])}
    return out


def run_score(dl, name, out):
    for gate in {"IT2a", name}:
        if not t1663.load_json(out, f"control_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: the positive control failed, so {name} is not scored")
    design = t1663.committed_design(dl, name, out)
    groups = subsets(design)
    null = t1663.null_values(design, groups)
    if t1663.quantile(null["all"], 99) != t1663.load_json(out, f"forecast_{name}.json")["null_q99"]:
        raise ValueError("null differs from the forecast's")
    observed = t1663.statistics(design, groups, design["observed"])
    result = {k: t1663.judge(observed[k], null[k]) for k in groups}
    p = result["all"]["p"]
    cells = [{"page": c["page"], "pair": c["pair"], "z": (o - e) / math.sqrt(v)}
             for c, o, e, v in zip(design["cells"], design["observed"], design["E"], design["V"])]
    strict = design_of(dl, name, section_hand=True)
    strict_groups = subsets(strict)
    strict_observed = t1663.statistics(strict, strict_groups, strict["observed"])
    strict_null = t1663.null_values(strict, strict_groups)
    low, high = null["all"][0], null["all"][-1]
    width = (high - low) / 60
    bins = [0] * 60
    for v in null["all"]:
        bins[min(59, int((v - low) / width))] += 1
    t1663.dump(out, f"score_{name}.json", {
        "groups": result, "cells": cells,
        "verdict": "supported" if p < .01 else "refuted" if p > .05 else "mixed",
        "null_histogram": {"low": low, "width": width, "counts": bins},
        "t1663_correlation": correlations(name, cells, design),
        "section_hand_not_deciding": {k: t1663.judge(strict_observed[k], strict_null[k]) for k in strict_groups},
        "section_hand_cells": {k: len(v) for k, v in strict_groups.items()}})


def check():
    t1663.check()
    apply_rule()
    for name, size in (("IT2a", 12 + 8), ("GC2a", 12 + 8)):
        lists = twin_lists(name)
        assert [len(lists["e"]), len(lists["i"])] == [12, 9]
        index = twin_index(lists)
        assert len(index) == 2 * size and "aiiin" not in index
        assert index["aiin"][0][::2] == ("i", 1) and index["ain"][0][::2] == ("i", 0)
        assert index["cheedy"][0][::2] == ("e", 1) and index["chedy"][0][::2] == ("e", 0)
    # 8 tokens a page over one stratum: V is 16/15, kept at the floor of 1 and cut at T1663's 2
    pages = [("a", {"L": "A"}, []), ("b", {"L": "B"}, [])]
    stream = [(page, "e", ("A", "e", 0, 0), int(i < ones))
              for page, ones in ((0, 6), (1, 2)) for i in range(8)]
    design = t1663.build(pages, iter(stream))
    design["twins"] = {}
    assert design["V"] == [16 / 15, 16 / 15] and design["observed"][:2] == [6, 2]
    assert sorted(subsets(design)) == ["all", "language A", "language B", "pair e",
                                       "pair e language A", "pair e language B"]
    rng = random.Random(3)
    gaps = [abs(a - b) for a, b in (t1663.planted(design, rng)[:2] for _ in range(4000))]
    rng = random.Random(3)
    plain = [abs(a - b) for a, b in (t1663.redeal(design, rng)[:2] for _ in range(4000))]
    assert sum(gaps) > sum(plain)
    got = page_scores([{"page": "a", "pair": "e", "z": 2.0}, {"page": "a", "pair": "i", "z": -1.0}],
                      {("a", "e"): 4.0, ("a", "i"): 9.0})
    assert got["a"][0] == 2.5 and abs(got["a"][1] - 1 / math.sqrt(13)) < 1e-12
    print("t1679 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1679"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    apply_rule()
    {"cells": run_cells, "forecast": t1663.run_forecast, "control": run_control,
     "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()
