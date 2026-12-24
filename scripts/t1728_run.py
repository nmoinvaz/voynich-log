"""T1728: T1724's page-unit test with the drift gate written as a size check.

Method: results/t1728/plan.md.

Usage: t1728_run.py check | cells|control|forecast|score FILE DL [--out DIR]
Units, halves, statistic, null, planted copies and the score are t1724_run's. This file sets the
seeds and replaces the two gates.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1724_run as base  # noqa: E402

BASE_SHA = "759184a7e1fed3a5fe355c2fb504a8c0f4f6d9525e9bf65e94e8da12c7a61d20"
base.NULL_SEED = 1728
FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED = 17281, 17282, 17283
DRIFT_SEED, APART_SEED, NOISE_SEED = 17284, 17285, 17286
COPIES, NEED_PAGE, MOST_DRIFT, DRAWS, NEED_DRAWS, SECONDS = 1000, 970, 20, 20, 18, 200


def pinned():
    if t1663.sha(ROOT / "scripts" / "t1724_run.py") != BASE_SHA:
        raise SystemExit("scripts/t1724_run.py: unexpected SHA-256")


def copies_of(s, draw, count, masks):
    """Counts of planted copies by p. A copy stops once its p is sure to be above .05."""
    view = s["main"]
    small, large = base.first_hits(base.ALPHA), base.first_hits(base.WEAK)
    above_0 = not_above_0 = below_05 = above_05 = 0
    gs, abs_, bcs = [], [], []
    for _ in range(count):
        g, ab, bc, hits = base.test(base.values_of(view, view["pairs"], draw()), masks, large)
        gs.append(g)
        abs_.append(ab)
        bcs.append(bc)
        above_0 += hits < small and g > 0
        not_above_0 += hits < small and g <= 0
        below_05 += hits < large
        above_05 += hits >= large

    def spread(values):
        ordered = sorted(values)
        return {"min": ordered[0], "median": t1663.quantile(ordered, 50), "max": ordered[-1]}

    return {"copies": count, "p_below_01": above_0 + not_above_0, "p_below_01_G_above_0": above_0,
            "p_below_05": below_05, "p_above_05": above_05,
            "G": spread(gs), "r_AB": spread(abs_), "r_BC": spread(bcs)}


def masks_of(s):
    n = len(s["main"]["pairs"])
    if n < 3:
        raise SystemExit("fewer than 3 page pairs, so undecided")
    return base.swaps(n)


def control_record(s, draws=DRAWS):
    masks = masks_of(s)
    positive = copies_of(s, base.page_draw(s, CONTROL_SEED), draws, masks)
    return {"positive": positive, "need": NEED_DRAWS,
            "pass": positive["p_below_01_G_above_0"] >= NEED_DRAWS,
            "not_deciding_unplanted_arm": copies_of(s, base.redeal_draw(s, NULL_ARM_SEED), draws, masks)}


def passes(page, drift, copies):
    return (page["p_below_01_G_above_0"] * COPIES >= NEED_PAGE * copies,
            drift["p_below_01"] * COPIES <= MOST_DRIFT * copies)


def forecast_record(s, copies=COPIES, seconds=SECONDS):
    """Counts alone: no observed A count enters any value."""
    masks = masks_of(s)
    page = copies_of(s, base.page_draw(s, FORECAST_SEED), copies, masks)
    drift = copies_of(s, base.drift_draw(s, DRIFT_SEED), copies, masks)
    pass_page, pass_drift = passes(page, drift, copies)
    return {"pairs": len(s["main"]["pairs"]), "page_effect": page, "drift": drift,
            "need_page": NEED_PAGE, "most_drift": MOST_DRIFT,
            "pass_page": pass_page, "pass_drift": pass_drift, "pass": pass_page and pass_drift,
            "not_deciding_page_lean_apart_per_class":
                copies_of(s, base.apart_draw(s, APART_SEED), seconds, masks),
            "not_deciding_drift_noise_sd":
                copies_of(s, base.drift_draw(s, NOISE_SEED, noise=base.SD), seconds, masks)}


def run_cells(dl, name, out):
    base.run_cells(dl, name, out)
    stem = f"cells_{name}.json"
    if (out / stem).read_bytes() != (ROOT / "results" / "t1724" / stem).read_bytes():
        raise ValueError(f"{stem} differs from T1724's")


def run_control(dl, name, out):
    t1663.dump(out, f"control_{name}.json", control_record(base.committed(dl, name, out)))


def run_forecast(dl, name, out):
    if not t1663.load_json(out, f"control_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the positive control failed, so nothing more is run")
    t1663.dump(out, f"forecast_{name}.json", forecast_record(base.committed(dl, name, out)))


def check():
    """T1724's self-test of the score path under this seed, then the new gates on made-up counts."""
    assert base.NULL_SEED == 1728
    base.check()

    def arm(page, drift):
        return passes({"p_below_01_G_above_0": page}, {"p_below_01": drift}, 1000)

    assert arm(970, 20) == (True, True) and arm(969, 21) == (False, False)
    import random
    rng = random.Random(2)
    values = [[rng.gauss(0, 1) for _ in range(30)] for _ in range(3)]
    masks = base.swaps(30)
    full = base.test(values, masks)[3]
    stopped = base.test(values, masks, base.first_hits(base.WEAK))[3]
    assert stopped == min(full, base.first_hits(base.WEAK))
    words = {"ch": ("chy", "shy"), "e": ("cheedy", "chedy")}
    index = {w: [(cls, 0, label)] for cls, (x, y) in words.items() for w, label in ((x, 1), (y, 0))}
    pages = []
    for n in range(24):
        lines = []
        for _ in range(6):
            mid = [words[cls][rng.random() > .5] for cls in ("ch", "e") for _ in range(5)]
            lines.append(("B", "?", ["x", *mid, "x"]))
        pages.append((f"f{n // 2 + 1}{'rv'[n % 2]}", {"Q": "A" if n < 12 else "B", "L": "B"}, lines))
    meta = base.t1674.meta_of(pages)
    s = base.assemble(pages, meta, index, base.t1701_run.place_pairs(meta)[0])
    record = forecast_record(s, copies=4, seconds=2)
    assert record["page_effect"]["copies"] == 4 and record["drift"]["copies"] == 4
    assert record["pass"] == (record["pass_page"] and record["pass_drift"])
    control = control_record(s, draws=3)
    assert control["positive"]["copies"] == 3 and control["pass"] is False
    print("t1728 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1728"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    pinned()
    if args == ["check"]:
        return check()
    phase, name, dl = args
    {"cells": run_cells, "control": run_control, "forecast": run_forecast,
     "score": base.run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()
