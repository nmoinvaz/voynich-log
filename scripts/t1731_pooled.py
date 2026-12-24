"""Post hoc, from counts alone: the power forecast with one cell per page, all twins pooled.

It computes no z of the manuscripts and does not touch the verdict.

Usage: t1731_pooled.py DL PART SCRATCH      then  t1731_pooled.py merge OUT SCRATCH
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1731 as t  # noqa: E402


def forecast(ms):
    design = t.build(ms, t.twins_of(ms), pooled=True)
    if not design["cells"]:
        return {"cells": 0, "pass": False}
    q99 = t.t1663.quantile(t.null_of(design), 99)
    values = sorted(t.planted_values(design, t.COPIES, t.FORECAST_SEED))
    above = sum(v - t.SLACK > q99 for v in values)
    return {"cells": len(design["cells"]), "null_q99": q99, "above_q99": above, "need": t.NEED_COPIES,
            "pass": above >= t.NEED_COPIES, "planted_median": t.t1663.quantile(values, 50)}


if sys.argv[1] == "merge":
    merged = {}
    for part in range(t.PARTS):
        merged.update(t.load_json(sys.argv[3], f"pooled_{part}.json"))
    t.dump(sys.argv[2], "pooled_forecast.json", merged)
else:
    corpus = t.t1731_load.corpus(sys.argv[1])
    part = int(sys.argv[2])
    t.dump(sys.argv[3], f"pooled_{part}.json",
           {key: forecast(corpus[key]) for key in list(corpus)[part::t.PARTS]})
