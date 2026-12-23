"""T1678: T1671 with cells at V of .5 or more and a plant of .6 log-odds.
Method: results/t1678/plan.md.

Usage: t1678.py check | cells|forecast|control|score FILE DL [--out DIR]
"""
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1671  # noqa: E402

MIN_V, SHIFT = Fraction(1, 2), 0.6
NULL_SEED, FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED = 1678, 16781, 16782, 16783


def configure():
    t1663.MIN_V, t1663.SHIFT = MIN_V, SHIFT
    t1663.NULL_SEED = t1671.NULL_SEED = NULL_SEED
    t1671.FORECAST_SEED, t1671.CONTROL_SEED = FORECAST_SEED, CONTROL_SEED


def run_control(dl, name, out):
    """The planted control, then as many unplanted copies beside it."""
    t1671.run_control(dl, name, out)
    q99 = t1671.load_json(out, f"forecast_{name}.json")["null_q99"]
    design = t1671.committed_design(dl, name, out)
    groups = t1671.subsets(design)
    rng = random.Random(NULL_ARM_SEED)
    values = [t1663.statistics(design, groups, t1663.redeal(design, rng))["all"] for _ in range(t1663.DRAWS)]
    t1671.dump(out, f"null_arm_{name}.json",
               {"null_q99": q99, "draws": values, "above_q99": sum(v > q99 for v in values)})


def check():
    t1671.check()
    configure()
    paras = [("a", 1, {"L": "A"}, []), ("a", 2, {"L": "A"}, [])]

    def design_for(per_paragraph, ones):
        stream = [(u, "ch", ("A", "ch", 0, 0, "a"), int(i < ones[u]))
                  for u in (0, 1) for i in range(per_paragraph)]
        return t1671.build(paras, iter(stream))

    # 3 and 3 tokens with 3 A forms give V = .45, under the floor; 4 and 4 with 4 give V = 4/7
    assert design_for(3, (2, 1))["cells"] == []
    design = design_for(4, (3, 1))
    assert design["V"] == [4 / 7, 4 / 7] and design["observed"][:2] == [3, 1]

    def mean_square(omega):
        weights = [math.comb(4, x) * math.comb(4, 4 - x) * omega ** x for x in range(5)]
        return sum(w * (x - 2) ** 2 for x, w in enumerate(weights)) / sum(weights)

    # half the sign draws agree (odds unchanged), half differ (odds ratio exp(2 x .6))
    want = (mean_square(1) + mean_square(math.exp(2 * SHIFT))) / 2
    rng = random.Random(1)
    got = [t1663.planted(design, rng) for _ in range(40000)]
    assert all(g[0] + g[1] == 4 for g in got)
    assert abs(sum((g[0] - 2) ** 2 for g in got) / 40000 - want) < .02, want
    assert t1663.NULL_SEED == 1678 and t1671.FORECAST_SEED == 16781
    print("t1678 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1678"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    configure()
    phase, name, dl = args
    {"cells": t1671.run_cells, "forecast": t1671.run_forecast,
     "control": run_control, "score": t1671.run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()
