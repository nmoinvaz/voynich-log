"""Isolate ordering, sampler and seed-window effects on the power gate."""
from pathlib import Path
import csv
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1305_blind as b


def run(dl, folder):
    zl, langs = b.load(dl/"ivtff/ZL3b-n.txt")
    it, _ = b.load(dl/"ivtff/IT2a-n.txt")
    b.LEFT = ("y", "n", "l", "r", "o", "s", "m/g", "other")
    b.RIGHT = ("o", "ch/sh", "q", "d", "a", "l/r", "gallows", "other")
    rows, _ = b.align(zl, it, langs)
    directory = folder/"order_only"
    directory.mkdir()
    b.gate([r[3] for r in rows], directory)
    def read(file):
        with file.open() as f:
            return list(csv.DictReader(f))
    blind = read(folder/"blind/gate.csv")
    order = read(directory/"gate.csv")
    final = read(folder/"review/gate.csv")
    one = final[1:]+read(folder/"review/extra_seed.csv")
    for x, y in zip(order, one, strict=True):
        assert all(x[k] == y[k] for k in ("marks", "joins", "rho"))
    matrix = []
    for stage, trials in (("blind", blind), ("order", order), ("exchange", one), ("review", final)):
        detected = sum(int(v["detected"]) for v in trials)
        matrix.append((stage, detected, " ".join(v["trial"] for v in trials if v["detected"] == "0")))
    b.write(folder/"stages.csv", "stage detections missed_trial_ids", matrix)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
