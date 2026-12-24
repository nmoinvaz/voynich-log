"""T1755: the forecast's other reading, with the correlation planted on z itself. Not deciding.

Each scored page draws z1 and z2 as standard normals correlating at .3, as T1752's forecast planted z.
Counts only. Written after the forecast.

Usage: t1755_zplant.py DL OUT
"""
import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1755 as m  # noqa: E402

held = {}


def start(dl, out):
    held["test"] = m.Test(m.committed_units(dl, out)[1])


def part_of(part):
    test, step = held["test"], math.sqrt(1 - m.RHO * m.RHO)
    below = 0
    for i in range(part, m.COPIES, m.PARTS):
        rng = random.Random(m.FORECAST_SEED * 100000 + i)
        z1 = [rng.gauss(0, 1) for _ in range(test.n)]
        z2 = [m.RHO * x + step * rng.gauss(0, 1) for x in z1]
        below += test.below_alpha(z1, z2)
    return below


def main(dl, out):
    with ProcessPoolExecutor(m.PARTS, initializer=start, initargs=(dl, out)) as pool:
        below = sum(pool.map(part_of, range(m.PARTS)))
    m.t.dump(out, "zplant.json", {"copies": m.COPIES, "rho": m.RHO, "below_alpha": below, "need": m.NEED_COPIES})


if __name__ == "__main__":
    main(*sys.argv[1:])
