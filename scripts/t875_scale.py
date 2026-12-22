"""T875, after the score: T over its shuffle mean for plants of known size on shuffled heads.

Usage: t875_scale.py IVTFF_DIR OUTDIR
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t875_head as h

RUNS, SHARES = 100, (0, .25, .5)

ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
result = {}
for name in h.t.FILES:
    ps, _ = h.load(ivtff, name)
    result[name] = {}
    for share in SHARES:
        got = []
        for i in range(RUNS):
            rng = h.seeded(f"scale:{name}:{share}:{i}")
            labels = h.shuffled(ps, rng)
            got.append(h.test(h.plant(ps, labels, share, rng), labels, h.generator(rng), h.GATE_DRAWS))
        ratios = sorted(g["ratio"] for g in got)
        result[name][str(share)] = {"runs": RUNS, "found": sum(g["p"] <= h.ALPHA for g in got),
                                    "median": (ratios[49] + ratios[50]) / 2,
                                    "5%": ratios[4], "95%": ratios[95]}
        print(name, share, result[name][str(share)])
h.t.save(out, "scale", result)
