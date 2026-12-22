"""T854, exploratory, no verdict: the main rule under other shuffle seeds.

Usage: t854_stability.py IVTFF_DIR OUTDIR
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t854_carry as c

SEEDS = 20


def main():
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    result = {"seeds": SEEDS, "draws each": c.DRAWS}
    for name in c.NAMES:
        text = c.Text(c.load(ivtff, name)[0])
        got = [text.measure(text.mark, text.sets(c.stream(f"{name} stability {n}"), [c.MAIN])[0]) for n in range(SEEDS)]
        r = [g["r"] for g in got]
        result[name] = {"r at least .015": sum(x >= c.FLOOR for x in r), "p at most .005": sum(g["p"] <= c.ALPHA for g in got),
                        "mean r": float(np.mean(r)), "r range": [min(r), max(r)], "p range": [min(g["p"] for g in got), max(g["p"] for g in got)],
                        "r against all draws": float((got[0]["mean"] - np.mean([g["null"] for g in got])) / np.mean(c.Text.residual(text, text.mark) ** 2))}
        print(name, json.dumps(result[name]), flush=True)
    c.t.save(out, "stability", result)


if __name__ == "__main__":
    main()
