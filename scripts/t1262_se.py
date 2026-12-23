"""Diagnostic run after the checks: how far the ZL3b post-stem lower interval end moves between seeds."""
import random
from pathlib import Path

import t1262_recount as t


def main():
    path = Path.home() / "Source/voynich-log/dl/ivtff" / t.FILES["ZL3b"]
    pages = t.by_page(t.units(t.line_pairs(path, t.REVIEWED), t.REVIEWED)["post"])
    los = [t.interval(pages, random.Random(f"se-{r}"))[0] for r in range(200)]
    mean, sd = t.mean_sd(los)
    print(f"200 replicates of {t.BOOT} draws: lo mean {mean:.4f}, sd {sd:.4f}, min {min(los):.4f}, max {max(los):.4f}")
    print(f"T721 1.30: distance {1.30 - mean:.4f}, 3 sd + 0.005 = {3 * sd + .005:.4f}; replicates at or above 1.295: "
          f"{sum(x >= 1.295 for x in los)}")


if __name__ == "__main__":
    main()
