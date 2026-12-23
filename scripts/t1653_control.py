"""T1653 control with the chained twin calibrated after the others. Method: results/t1653/plan.md.

In t1653.calibrate all forms are bisected at once, so the form two steps up a chain (aiiin over aiin over
ain) is bisected while the form under it is still moving, and its bracket can shut out the answer. Here
forms are bisected level by level, each level with the levels under it already fixed.

Usage: t1653_control.py check | control DL  [--out DIR]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1653  # noqa: E402
from t1653 import PLANT, t1600  # noqa: E402

TOLERANCE = 0.001


def levels(pairs):
    """Longer forms, grouped so that each form's shorter forms are in an earlier group or never moved."""
    left = {a for a, _ in pairs}
    out = []
    while left:
        level = sorted(a for a in left if not any(b in left for x, b in pairs if x == a))
        out.append(level)
        left -= set(level)
    return out


def calibrate(lines, pairs, target=PLANT, copies=t1653.CALIBRATION, steps=t1653.STEPS, tolerance=TOLERANCE):
    longer = sorted({a for a, _ in pairs})
    seeds = [f"{t1653.SEED}:calibrate:{k}" for k in range(copies)]

    def mean_ds(probs):
        total = dict.fromkeys(pairs, 0.0)
        for seed in seeds:
            for pair, d in t1653.pair_ds(pairs, t1600.totals(t1653.plant_copy(lines, probs, seed))).items():
                total[pair] += d
        return {pair: v / copies for pair, v in total.items()}

    base = mean_ds(dict.fromkeys(longer, 0.0))

    def rises(probs):
        now = mean_ds(probs)
        by = {a: [p for p in pairs if p[0] == a] for a in longer}
        return {a: sum(now[p] - base[p] for p in ps) / len(ps) for a, ps in by.items()}

    probs = dict.fromkeys(longer, 0.0)
    for n, level in enumerate(levels(pairs)):
        low, high = dict.fromkeys(level, 0.0), dict.fromkeys(level, 1.0)
        for step in range(steps):
            probs.update({a: (low[a] + high[a]) / 2 for a in level})
            now = rises(probs)
            for a in level:
                (low if now[a] < target else high)[a] = probs[a]
            print(f"level {n + 1} calibration step {step + 1} of {steps}", flush=True)
        probs.update({a: (low[a] + high[a]) / 2 for a in level})
    final = rises(probs)
    missed = {a: v for a, v in final.items() if abs(v - target) > tolerance}
    if missed:
        raise ValueError(f"calibration missed the target: {missed}")
    return probs, final


def check():
    words = ["x", "daiiin", "a", "daiin", "b", "dain", "c", "d", "e", "x"]
    pairs = [("daiiin", "daiin"), ("daiin", "dain")]
    assert levels(pairs) == [["daiin"], ["daiiin"]]
    probs, rise = calibrate([("A", "1", words)] * 40, pairs, target=0.1, copies=50, steps=10, tolerance=0.02)
    assert all(0 < probs[a] < 1 for a in probs) and probs["daiiin"] > probs["daiin"]
    print("check passed")


def main():
    args = sys.argv[1:]
    if args == ["check"]:
        return check()
    if args[0] != "control":
        raise SystemExit(__doc__)
    t1653.calibrate = calibrate
    t1653.main()


if __name__ == "__main__":
    main()
