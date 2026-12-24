"""T1755: after a missed forecast, the lean correlation that gives 970 of 1,000 copies.

Method: results/t1755/plan.md. Counts only; each rho reuses the forecast's copy generators.

Usage: t1755_bisect.py DL OUT
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1755 as m  # noqa: E402

STEPS = 7
held = {}


def start(dl, out):
    held["units"] = m.committed_units(dl, out)[1]
    held["test"] = m.Test(held["units"])


def part_of(job):
    rho, part = job
    return m.copies_below(held["test"], held["units"], rho, m.FORECAST_SEED,
                          range(part, m.COPIES, m.PARTS))


def main(dl, out):
    forecast = m.t.load_json(out, "forecast.json")
    if forecast["pass"]:
        raise SystemExit("the forecast passed, so there is nothing to search for")
    with ProcessPoolExecutor(m.PARTS, initializer=start, initargs=(dl, out)) as pool:
        def below(rho):
            count = sum(pool.map(part_of, [(rho, part) for part in range(m.PARTS)]))
            print(rho, count, flush=True)
            return count

        if below(m.RHO) != forecast["below_alpha"]:
            raise ValueError("the forecast is not reproduced")
        low, high = m.RHO, 1.0
        points = [[low, forecast["below_alpha"]], [high, below(high)]]
        if points[-1][1] < m.NEED_COPIES:
            high = None
        for _ in range(STEPS if high else 0):
            middle = (low + high) / 2
            points.append([middle, below(middle)])
            low, high = (low, middle) if points[-1][1] >= m.NEED_COPIES else (middle, high)
    m.t.dump(out, "bisect.json", {"need": m.NEED_COPIES, "copies": m.COPIES, "points": sorted(points),
                                  "rho_below": low, "rho_reaching": high})


if __name__ == "__main__":
    main(*sys.argv[1:])
