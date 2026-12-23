#!/usr/bin/env python3
"""T1452, after the judged run: does the Voynich best P depend on the null draws?

usage: t1452_bestp.py DL OUT.json [--seeds K]
Scores each transcription's own events under the reviewed reading with null seeds 0..K-1, and
again with all K * 500 draws pooled into one null mean.
"""
import argparse
import json
import math
import os
import random
from collections import Counter

import t1452_recount as t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dl")
    ap.add_argument("out")
    ap.add_argument("--seeds", type=int, default=20)
    a = ap.parse_args()
    t.below_normal()
    conv = t.REVIEWED
    periods = t.PERIODS[::conv["pstep"]]
    out = {}
    for name, fname in t.FILES.items():
        paras = t.load(os.path.join(a.dl, fname), conv)
        real = [[e for _, _, e in para] for para in paras]
        starts = [t.starts_of(p) for p in paras]
        counts = [0] * (t.MAXD + 1)
        for st, pats in zip(starts, real):
            t.add_pairs(counts, st, pats)
        obs = t.rvector(counts, conv)[1]
        totals, rows = [0.0] * len(periods), []
        for seed in range(a.seeds):
            rng = random.Random(seed)
            sums = [0.0] * len(periods)
            for _ in range(500):
                counts = [0] * (t.MAXD + 1)
                for para, st, pats in zip(paras, starts, real):
                    t.add_pairs(counts, st, t.shuffled(para, pats, conv, rng))
                sums = [x + y for x, y in zip(sums, t.rvector(counts, conv)[1])]
            totals = [x + y for x, y in zip(totals, sums)]
            ratio = [o * 500 / m for o, m in zip(obs, sums)]
            k = max(range(len(periods)), key=ratio.__getitem__)
            rows.append({"seed": seed, "best_p": periods[k], "S": ratio[k]})
        ratio = [o * 500 * a.seeds / m for o, m in zip(obs, totals)]
        top = sorted(range(len(periods)), key=ratio.__getitem__, reverse=True)[:3]
        out[name] = {
            "seeds": rows,
            "best_p_counts": dict(Counter(str(r["best_p"]) for r in rows)),
            "pooled_top3": [[periods[k], ratio[k]] for k in top],
            "S_min": min(r["S"] for r in rows), "S_max": max(r["S"] for r in rows),
        }
        print(name, out[name]["best_p_counts"], out[name]["pooled_top3"], flush=True)
    with open(a.out, "w", newline="\n") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write("\n")


if __name__ == "__main__":
    main()
