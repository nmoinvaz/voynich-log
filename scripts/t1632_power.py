"""Power of the planted control from page sizes and pooled stratum mixes only. No page share of the file is used.

Usage: t1632_power.py DL OUT
"""
import json, random, sys
from pathlib import Path

import t1632_lib as L

SIMS = 2000


def ratio(strata):
    used = L.usable(strata, len(L.VOWELS))
    return sum(L.chi2(s, u, w) for _, s, u, w, _ in used) / sum(d for *_, d in used)


def main(dl, out):
    report = {}
    for name in ("GC2a", "ZL3b"):
        strata = L.load(dl, name)
        used = L.usable(strata, len(L.VOWELS))
        null = sorted(ratio(L.shuffled(strata, random.Random(f"1632-power-null-{name}-{i}"))) for i in range(SIMS))
        crit = null[int(SIMS * (1 - L.ALPHA))]
        plant = sorted(ratio(L.planted(strata, random.Random(f"1632-power-plant-{name}-{i}"))) for i in range(SIMS))
        power = sum(x > crit for x in plant) / SIMS
        report[name] = dict(
            pages_eligible=sum(len(p) for _, p in strata), pages_scored=sum(len(u[1]) for u in used),
            units_scored=sum(len(u[2]) for u in used), df=sum(u[4] for u in used), sims=SIMS,
            null_99th_ratio=crit, planted_median_ratio=plant[SIMS // 2], power=power,
            strata=[dict(key=list(k), pages=len(p), sizes=sorted(sum(c) for _, c in p),
                         mix=[sum(c[v] for _, c in p) / sum(sum(c) for _, c in p) for v in range(len(L.VOWELS))])
                    for k, p in strata])
        print(name, {k: v for k, v in report[name].items() if k != "strata"})
    Path(out).write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
