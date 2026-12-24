"""T1736: T1731 with one cell per page, all its twins pooled, and each twin as its own stratum.

Method: results/t1736/plan.md.

Usage: t1736.py check
       t1736.py counts|control DL OUT
       t1736.py forecast|score DL OUT PART SCRATCH
       t1736.py merge forecast|score OUT SCRATCH
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1731 as t  # noqa: E402

t.FORECAST_SEED, t.CONTROL_SEED = 17361, 17362
t.t1663.NULL_SEED = 1736


def build(ms, twins, by_fifth=False, context=False, gt=None):
    """One cell per page. `gt` keeps only the pages with that ground-truth mark."""
    t.t1663.GLYPHS = ("all",)
    pages = [(page["id"], {}, None) for page in ms["pages"]]
    rows = ((page, cell, key if by_fifth else key[:-1], label)
            for page, cell, key, label in t.stream(ms, twins, pooled=True, context=context)
            if gt is None or ms["pages"][page]["gt"] == gt)
    return t.t1663.build(pages, rows)


def score_one(ms, key, out):
    twins, design = t.committed_design(ms, key, out)
    deciding = t.reading(design)
    if deciding["null_q99"] != t.load_json(out, "forecast.json")[key]["null_q99"]:
        raise ValueError(f"{key}: null differs from the forecast's")
    side = {"twin_by_fifth_strata": t.reading(build(ms, twins, by_fifth=True))}
    if ms["language"] == "Middle Dutch":
        side["scribe_and_work_held"] = t.reading(build(ms, twins, context=True))
        side["ground_truth_pages_only"] = t.reading(build(ms, twins, gt=True))
        side["machine_read_pages_only"] = t.reading(build(ms, twins, gt=False))
        marks = [ms["pages"][page]["gt"] for page, *_ in t.stream(ms, twins, pooled=True)]
        side["ground_truth_token_share"] = sum(marks) / len(marks)
    return {"language": ms["language"], **deciding, "not_deciding": side}


def counts(dl, out):
    """T1731's counts step with this cell, stopping unless the twin lists are T1731's."""
    t.main()
    theirs = t.load_json(t.t1731_load.ROOT / "results" / "t1731", "counts.json")
    ours = t.load_json(out, "counts.json")
    if {k: v["twins"] for k, v in ours.items()} != {k: v["twins"] for k, v in theirs.items()}:
        raise ValueError("twin lists differ from T1731's")
    print("twin lists equal T1731's")


def check():
    # one twin is mostly abbreviated, the other mostly full, on two pages of 40 tokens each
    lines = []
    for page, ones in ((0, (14, 2)), (1, (6, 8))):
        for word, short, total in (("de", ones[0], 20), ("in", ones[1], 20)):
            for i in range(total):
                middle = (word[0] + "̄", True, word) if i < short else (word, False, None)
                lines.append((page, [("x", False, None), middle, ("y", False, None), ("x", False, None)],
                              ("s", "w")))
    ms = {"language": "Middle Dutch", "pages": [{"id": "a", "gt": True}, {"id": "b", "gt": False}],
          "lines": lines, "stats": {}}
    twins = t.twins_of(ms)
    assert twins == {"de": (20, 20), "in": (30, 10)}, twins
    design = build(ms, twins)
    v = [20 * 20 * k * (40 - k) / (40 * 40 * 39) for k in (20, 10)]
    assert [c["tokens"] for c in design["cells"]] == [40, 40] and design["E"] == [15, 15]
    assert abs(design["V"][0] - sum(v)) < 1e-12 and design["observed"][:2] == [16, 14]
    assert len(design["strata"]) == 2 and len(build(ms, twins, by_fifth=True)["strata"]) == 2
    assert build(ms, twins, gt=True)["tokens"] == 40 and build(ms, twins, gt=False)["tokens"] == 40
    strata = t.stratum_groups(design)
    drawn = t.planted(design, strata, [1.0, -1.0], t.random.Random(1))
    assert sum(drawn[:2]) == 30
    assert t.t1663.NULL_SEED == 1736 and t.record(ms, twins)["cells"][0][:3] == ["a", "all", 40]
    print("check passed")


t.build, t.score_one = build, score_one

if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    elif sys.argv[1] == "counts":
        counts(*sys.argv[2:])
    else:
        t.main()
