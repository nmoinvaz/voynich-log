"""T835. How often a shuffled copy meets the gate's supported rule by chance.

Usage: t835_chance.py IVTFF_DIR OUTDIR
Draws shuffles only and never counts the text as written.
"""
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t
import t835_clumps as c

BLOCKS, BLOCK = 100, 2000


def block(task):
    name, n = task
    text = c.STATE[name]
    return text.count(text.shuffles(text.real, c.stream(f"{name} chance {n}"), BLOCK), "line")[:2]


def main():
    t.check(len(sys.argv) == 3, __doc__)
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    result = {"shuffles": BLOCKS * BLOCK}
    with Pool(c.WORKERS, c.start, (ivtff,)) as pool:
        for name in t.FILES:
            x, xu = np.concatenate(pool.map(block, [(name, n) for n in range(BLOCKS)]), axis=1)
            high = np.sort(x)[-int(c.ALPHA * len(x))]
            met = (x >= (1 + c.BAR) * x.mean()) & (x >= high) & (xu > xu.mean())
            q = float(met.mean())
            result[name] = {"E": float(x.mean()), "SD": float(x.std()), "R at the .005 point": float(high / x.mean() - 1),
                            "chance supported per copy": q, "expected in 200 copies": c.PLAIN * q,
                            "chance of 1 or more in 200": 1 - (1 - q) ** c.PLAIN}
            print(name, {k: round(v, 5) for k, v in result[name].items()})
    both = 1 - np.prod([1 - result[name]["chance of 1 or more in 200"] for name in t.FILES])
    result["chance the plain arm fails in either reading"] = float(both)
    print("either reading", round(float(both), 3))
    t.save(out, "chance", result)


if __name__ == "__main__":
    main()
