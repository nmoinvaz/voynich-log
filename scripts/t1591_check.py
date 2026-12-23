"""T1591: compare T614's and F712's numbers with the recount.

usage: t1591_check.py DIR NULL_DRAWS_OF_TARGET OUTCSV blind|reviewed

"reviewed" takes T614's statistic definitions: SD about zero and percentiles by sorted index.
"""
import csv
import json
import math
import random
import sys
from pathlib import Path


def percentile(values, q):
    s = sorted(values)
    at = q * (len(s) - 1)
    lo = int(at)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (at - lo) * (s[hi] - s[lo])


# sorted index T614 and T600 read for each percentile of 2,000 and of 200 draws
INDEX = {(0.95, 2000): 1900, (0.5, 200): 100, (0.05, 200): 10, (0.95, 200): 189}


def indexed(values, q):
    return sorted(values)[INDEX[q, len(values)]]


def rms(values):
    return math.sqrt(sum(v * v for v in values) / len(values))


def sd(values):
    mean = sum(values) / len(values)
    return math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1))


def boot_se(values, statistic):
    rng = random.Random(1591)
    return sd([statistic(rng.choices(values, k=len(values))) for _ in range(2000)])


def share(hits_t, n_t, hits_o, n_o):
    """Tolerance in points."""
    if 0 < hits_t < n_t and 0 < hits_o < n_o:
        a, b = hits_t / n_t, hits_o / n_o
        var = a * (1 - a) / n_t + b * (1 - b) / n_o
    else:
        p = (hits_t + hits_o + 1) / (n_t + n_o + 2)
        var = p * (1 - p) * (1 / n_t + 1 / n_o)
    return 100 * 4 * math.sqrt(var) + 0.05


def main():
    d, n_null, outcsv, mode = Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
    at, spread = (indexed, rms) if mode == "reviewed" else (percentile, sd)
    real = json.loads((d / "real.json").read_text())
    ctl = json.loads((d / "ctl.json").read_text())
    t600 = json.loads((d / "t600.json").read_text())
    rows = [r for f in sorted(d.glob("plant_*.json")) for r in json.loads(f.read_text())["rows"]]
    assert [r["i"] for r in rows] == list(range(200))
    checks = []

    def add(name, target, own, tolerance, digits):
        checks.append([name, f"{target}", f"{own:.{digits}f}", f"{tolerance:.{digits}f}",
                       "pass" if abs(target - own) <= tolerance else "FAIL"])

    hits1 = sum(p < 0.05 for p in ctl["p"])
    hits2 = sum(r["p"] < 0.05 for r in rows)
    add("control1_share_pct", 6.0, hits1 / 2, share(12, 200, hits1, 200), 2)
    add("control2_share_pct", 49.5, hits2 / 2, share(99, 200, hits2, 200), 2)

    null = real["null"]
    own_sd = spread(null)
    add("permuted_rho_sd", 0.23, own_sd,
        4 * math.hypot(0.23 / math.sqrt(2 * (n_null - 1)), own_sd / math.sqrt(2 * (len(null) - 1))) + 0.005, 4)
    rhos = [r["rho"] for r in rows]
    for name, target, values, q, n_t in (
        ("permuted_rho_p95", 0.38, null, 0.95, n_null),
        ("plant_median_rho", 0.40, rhos, 0.5, 200),
        ("plant_p05_rho", 0.13, rhos, 0.05, 200),
        ("plant_p95_rho", 0.58, rhos, 0.95, 200),
        ("t600_plant_median_rho", 0.62, t600["rhos"], 0.5, 200),
    ):
        se = boot_se(values, lambda v: at(v, q))
        tol = 4 * math.hypot(se * math.sqrt(len(values) / n_t), se) + 0.005
        add(name, target, at(values, q), tol, 4)

    add("hand1_rho", -0.14, real["rho"], 4 * math.sqrt(2) * sd(real["rho_by_seed"]) + 0.005, 4)
    add("page_shuffles", 200, len(ctl["p"]), 0, 0)
    add("plants", 200, len(rows), 0, 0)
    add("real_perms", 2000, len(null), 0, 0)
    # every plant p is a whole number of 301sts
    add("plant_perms", 300, 300 if all(abs(r["p"] * 301 - round(r["p"] * 301)) < 1e-9 for r in rows) else 0, 0, 0)
    for name, ok in (("gate1_2_to_8_pct_passes", 2 <= hits1 / 2 <= 8), ("gate2_80_pct_fails", hits2 / 2 < 80),
                     ("call_control_failed", not (2 <= hits1 / 2 <= 8) or hits2 / 2 < 80)):
        checks.append([name, "yes", "yes" if ok else "no", "exact", "pass" if ok else "FAIL"])

    with open(outcsv, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T614", "recount", "tolerance", "pass"])
        w.writerows(checks)
    for c in checks:
        print(*c)
    print("hand1 rho", real["rho"], "p", real["p"], "blocks", real["blocks"], "words", real["words"],
          "lines", real["lines"], "pages", real["pages"])
    print("t600 blocks", t600["blocks"], "hand2 edge", t600["hand2_mean_edge"],
          "planted means", [round(x, 3) for x in t600["mean_edges"]])


if __name__ == "__main__":
    main()
