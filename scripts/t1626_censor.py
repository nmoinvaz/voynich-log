"""T1626, added after the control failed: what the clean-word filter does to a fade on text with no drift.

Synthetic lines only, no manuscript. Every mid-line word is `cho` or `sho` with equal chance at any
place, then T1626's own planted fade is applied. Writes results/t1626/censor.md.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1600  # noqa: E402
import t1626  # noqa: E402

LINES, PLACES, SEED = 200_000, 10, 1626
OUT = Path(__file__).resolve().parents[1] / "results" / "t1626" / "censor.md"


def corpus():
    rnd = random.Random(SEED)
    out = []
    for _ in range(LINES):
        reads = [rnd.choice(("cho", "sho")) for _ in range(PLACES)]
        out.append({"zl": [(w, (), ()) for w in reads], "it": reads, "gc": reads, "aligned": True,
                    "clean": [True] * PLACES})
    return out


def d(lines, clean_only):
    sums = {}
    for line in lines:
        last = len(line["zl"]) - 1
        for i in range(1, last):
            if line["clean"][i] or not clean_only:
                cell = sums.setdefault(line["zl"][i][0], [0, 0.0])
                cell[0] += 1
                cell[1] += i / last
    return t1600.statistic([("cho", "sho")], sums)[0]


def main():
    lines = corpus()
    md = ["# T1626: the clean filter on a text with no drift", "",
          f"Added after the control failed. {LINES:,} synthetic lines of {PLACES} words; no manuscript text.", "",
          f"Before the fade, D is {d(lines, False):+.4f}.", "",
          "| Arm | D all words | D clean words | Clean / all |", "|---|---:|---:|---:|"]
    for arm in t1626.ARMS:
        copy = t1626.planted(lines, f"{SEED}:censor", arm)
        every, clean = d(copy, False), d(copy, True)
        md.append(f"| {arm.replace('_only', '-only')} | {every:+.4f} | {clean:+.4f} | {clean / every:.2f} |")
    OUT.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
