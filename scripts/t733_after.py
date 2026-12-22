"""T733 checks made after seeing the result; the verdict does not use them.
Usage: t733_after.py REPO BIBLES SCRIPTS DL"""
from collections import Counter
import json
from math import isclose
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t733_strata as S
from t636_roles import row, table

SEEDS = range(1, 101)


def main(argv):
    S.T.exact.shares.old.vx.setup(Path(argv[1]), argv[4])
    data = S.load(Path(argv[1]), Path(argv[4]))
    saved = json.loads((S.ROOT / "t733/observed.json").read_text())["forward"]

    print("# T733 · Checks made after the result")
    print("\nNot registered. Line-matched compares the opener with its other line-mates only, so a small group does "
          "not pull the ratio toward 1.\nBoth columns use exactly the lines kept by the aiin test.")
    table("aiin, like for like", "Cell Mean-group-held Line-matched-held Mean-line-words Line-matched-whole-line "
                                 "Interval")
    like = {}
    for k in S.keys():
        kept = S.strata(data[k], S.GLYPH)[0]
        whole = [(p, "*", [w[S.UNIT] for w in line])
                 for (p, line), use in zip(data[k], S.kept_mask(data[k], S.GLYPH), strict=True) if use]
        point, lo, hi = like[k] = S.matched(whole, "aiin")
        row(k, f"{sum(len(m) for _, _, m in kept)/len(kept):.2f}", f"{saved[f'{k} aiin']['matched'][0]:.3f}",
            f"{sum(len(m) for _, _, m in whole)/len(whole):.2f}", f"{point:.3f}", f"{lo:.3f} to {hi:.3f}")
    (S.ROOT / "t733/after.json").write_text(json.dumps(like, indent=1, sort_keys=True) + "\n")

    # recounted without strata(): one pass over each line
    for k in S.keys():
        openers = Counter(line[0][0] for _, line in data[k])
        opens, expected, kept = 0, 0., 0
        for _, line in data[k]:
            mates = [u for g, u in line if g == line[0][0]]
            if openers[line[0][0]] >= S.FLOOR and len(mates) > 1:
                kept += 1
                opens += line[0][1] == "aiin"
                expected += mates.count("aiin")/len(mates)
        r = saved[f"{k} aiin"]
        S.check((kept, opens) == (r["kept"], r["opens"]) and isclose(expected, r["expected"]), "recount differs")
    print("\nA second count without the stratum code gives the same kept lines, opens and expected in all six cells.")

    table("aiin openers the test sees, by first glyph", "Cell Glyph All-openers-with-aiin Kept")
    for k in S.keys():
        keep = S.kept_mask(data[k], S.GLYPH)
        every = Counter(line[0][0] for _, line in data[k] if line[0][1] == "aiin")
        seen = Counter(line[0][0] for (_, line), use in zip(data[k], keep, strict=True) if use and line[0][1] == "aiin")
        S.check(sum(seen.values()) == saved[f"{k} aiin"]["opens"], "opens differ")
        for g in ("d", "s"):
            row(k, g, every[g], seen[g])
        row(k, "other", sum(every.values()) - every["d"] - every["s"], sum(seen.values()) - seen["d"] - seen["s"])

    table("Page draws under other seeds", "Cell Ratio Seeds-with-interval-above-1 Lowest-low Highest-low")
    for k in S.keys():
        kept = S.strata(data[k], S.GLYPH)[0]
        lows = []
        for seed in SEEDS:
            S.SEED = seed
            S.draws.cache_clear()
            point, lo, _ = S.pooled(kept, "aiin")
            lows.append(lo)
        row(k, f"{point:.3f}", f"{sum(x > 1 for x in lows)} of {len(SEEDS)}", f"{min(lows):.3f}", f"{max(lows):.3f}")


if __name__ == "__main__":
    main(sys.argv)
