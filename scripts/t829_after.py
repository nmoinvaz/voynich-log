"""T829, added after the score: what a tie spread through the word keeps with two last glyphs held.

Usage: t829_after.py IVTFF_DIR OUTDIR
The gate's match plant, so no real neighbor is read. No verdict rests on it.
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t829_junction as j


def one(task):
    name, weight, run = task
    text, rng = j.STATE[name], j.stream(name, "after", run)
    words, length = text.plant("match", weight, rng)
    return j.held_test(text.layout, text.starts, words, length, rng, tail=2)


def main():
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    gate = json.loads((out / "gate.json").read_text())
    names = list(j.t.FILES)
    result = {"runs": j.RUNS, "draws": j.DRAWS}
    with Pool(j.WORKERS, j.start, (ivtff, names)) as pool:
        for name in names:
            got = pool.map(one, [(name, gate[name]["arms"]["match"]["weight"], run) for run in range(j.RUNS)])
            result[name] = {"held": j.mean(got), "D at least the bar": int(sum(g["D"] >= j.BAR for g in got)),
                            "p at most .05": int(sum(g["pD"] <= j.t.ALPHA for g in got))}
            print(name, result[name], flush=True)
    j.t.save(out, "after", result)


if __name__ == "__main__":
    main()
