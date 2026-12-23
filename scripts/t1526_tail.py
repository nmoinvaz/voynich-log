"""T1526: frequency-test p of the 20% draws near .005, against 2,000,000 relabelings of the real pages."""

import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1526_recount import BENCHED, design, features, plant, read_pages  # noqa: E402

RELABELINGS = 2_000_000


def freq(rates, totals, y):
    n, ny = len(rates[0]), len(y)
    nx, value = n - ny, 0.0
    for column, (total, square_total) in zip(rates, totals):
        sy = qy = 0.0
        for i in y:
            v = column[i]
            sy += v
            qy += v * v
        sx, qx = total - sy, square_total - qy
        value += (sx / nx - sy / ny) ** 2 / ((qx - sx * sx / nx) / (nx - 1) / nx
                                             + (qy - sy * sy / ny) / (ny - 1) / ny)
    return value


def columns(rows):
    rates = [[row[k] for row in rows] for k in (0, 1)]
    return rates, [(sum(c), sum(v * v for v in c)) for c in rates]


def main():
    names, _, _, words = design(read_pages(sys.argv[1], True, False))
    glyphs = [[BENCHED.findall(w) for w in page] for page in words]
    base = [features(page) for page in glyphs]
    order = sorted(range(len(names)), key=names.__getitem__)
    observed = {}
    for d in (0, 4, 10):
        y = sorted(random.Random(496000 + d).sample(range(len(names)), 12))
        changed = random.Random(49600 + d)
        rows = list(base)
        for i in sorted(order[k] for k in y):
            rows[i] = features(plant(glyphs[i], 0.2, changed))
        observed[d] = freq(*columns([rows[i] for i in order]), y)
    rates, totals = columns([base[i] for i in order])
    rng = random.Random("t1526 tail")
    hits = dict.fromkeys(observed, 0)
    for _ in range(RELABELINGS):
        value = freq(rates, totals, rng.sample(range(len(names)), 12))
        for d, obs in observed.items():
            hits[d] += value >= obs - 1e-12
    print(json.dumps({"relabelings": RELABELINGS,
                      "p_freq": {d: (1 + h) / (RELABELINGS + 1) for d, h in hits.items()}}, indent=1))


if __name__ == "__main__":
    main()
