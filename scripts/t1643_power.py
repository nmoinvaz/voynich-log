"""T1643 power precheck from page sizes and pooled cell mixes. No page's twin share is used or written.

Only summaries are written, since the pooled mix of a small cell shows the share of its pages.

Usage: t1643_power.py DL OUT
"""
import json, random, sys
from pathlib import Path

import t1643_lib as M

SIMS = 2000


def ratio(cells):
    used = M.L.usable(cells, M.K)
    return sum(M.L.chi2(s, u, w) for _, s, u, w, _ in used) / sum(d for *_, d in used)


def main(dl, out):
    report = {}
    for name in ("GC2a", "ZL3b"):
        groups = M.twin_groups(name)
        cells = M.load(dl, name)
        keep = M.scored(cells)
        used = M.L.usable(keep, M.K)
        null = sorted(ratio(M.L.shuffled(keep, random.Random(f"1643-power-null-{name}-{i}"))) for i in range(SIMS))
        crit = null[int(SIMS * (1 - M.ALPHA))]
        plant = sorted(ratio(M.planted(keep, random.Random(f"1643-power-plant-{name}-{i}"), groups))
                       for i in range(SIMS))
        report[name] = dict(
            pages_eligible=len(M.pages_of(cells)), pages_scored=len(M.pages_of(keep)),
            tokens_scored=sum(len(u[2]) for u in used), cells=len(used), df=sum(u[4] for u in used), sims=SIMS,
            null_99th_ratio=crit, planted_median_ratio=plant[SIMS // 2], power=sum(x > crit for x in plant) / SIMS)
        print(name, report[name])
    Path(out).write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
