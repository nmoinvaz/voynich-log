"""T1755: each manuscript's share of the forecast's signal and noise, from the committed page counts.

Linear approximation of one planted copy: a page adds rho * SD^2 * sqrt(V1 V2) to the expected sum of
products and about (1 + SD^2 V1)(1 + SD^2 V2) to its variance. Written after the forecast; not deciding.

Usage: t1755_weight.py OUT
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1755 as m  # noqa: E402


def main(out):
    pages = m.t.load_json(out, "pages.json")
    square = m.LEAN_SD ** 2
    sums = {}
    for key, record in pages.items():
        v = [(row[3], row[5]) for row in record["cells"]]
        sums[key] = (math.fsum(m.RHO * square * math.sqrt(a * b) for a, b in v),
                     math.fsum((1 + square * a) * (1 + square * b) for a, b in v))
    signal = math.fsum(s for s, _ in sums.values())
    variance = math.fsum(n for _, n in sums.values())

    def ratio(keys):
        return math.fsum(sums[k][0] for k in keys) / math.sqrt(math.fsum(sums[k][1] for k in keys))

    m.t.dump(out, "weight.json", {
        "signal_over_sd": ratio(sums),
        "signal_over_sd_without_H1": ratio([k for k in sums if k != "H1"]),
        "manuscripts": {k: {"scored_pages": len(pages[k]["cells"]), "share_of_signal": s / signal,
                            "share_of_variance": n / variance, "signal_over_sd": ratio([k]) if n else 0.0}
                        for k, (s, n) in sums.items()}})


if __name__ == "__main__":
    main(*sys.argv[1:])
