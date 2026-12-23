"""Exploratory, added after the checks: how often a 500-draw z lands on each side of a bar.

Usage: t1321_noise.py IVTFF_DIR OUT.csv
"""
import csv
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
from t1321_recount import mean, sd  # noqa: E402
from t1321_reviewed import BASE, DRAWS, Model, read_lines, tokens  # noqa: E402

BATCHES = 200
CASES = (("IT2a-n", "end", "gap", "m", 3.0), ("IT2a-n", "end", "line", "y", 5.0),
         ("ZL3b-n", "end", "gap", "m", 3.0), ("ZL3b-n", "start", "line", "s", 23.9))


def main():
    data = Path(sys.argv[1])
    draws = {}
    with open(sys.argv[2], "w", newline="") as handle:
        w = csv.writer(handle, lineterminator="\n")
        w.writerow(["transcription", "side", "position", "glyph", "z all draws", "sd of 500-draw z",
                    "bar", "batches at or above bar", "batches"])
        for name, side, pos, glyph, bar in CASES:
            if (name, side) not in draws:
                model = Model(tokens(read_lines(data / f"{name}.txt", BASE), side, BASE), BASE)
                draws[name, side] = model, model.batches(f"t1321n-{name}-{side}", BATCHES)
            model, batches = draws[name, side]

            def z(ds):
                xs = [d[pos][glyph] for d in ds]
                return (model.raw[pos][glyph] - mean(xs)) / sd(xs)

            each = [z(b) for b in batches]
            w.writerow([name, side, pos, glyph, f"{z([d for b in batches for d in b]):.3f}", f"{sd(each):.3f}",
                        bar, sum(x >= bar for x in each), BATCHES])
            assert len(batches[0]) == DRAWS


if __name__ == "__main__":
    main()
