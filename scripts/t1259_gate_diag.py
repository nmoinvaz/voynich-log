"""T1259: how unusual is the published 15 of 20 for ZL3b-B paragraph-final? Usage: t1259_gate_diag.py DL OUT"""
import csv, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1259_recount as R  # noqa: E402

TRIALS = 20000


def main():
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    R.low_priority()
    cell = R.Cell(R.sample(R.load(dl, "ZL3b"), "B", "Final"))
    res = cell.gate(random.Random("t1259:diag"), TRIALS)[2]
    blocks = [sum(t["found"] for t in res[i:i + 20]) for i in range(0, TRIALS, 20)]
    with open(out / "gate_diag.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([
            ["cell", "trials", "found", "blocks_of_20", "blocks_at_or_under_15", "blocks_under_16"],
            ["Final ZL3b-B", TRIALS, sum(t["found"] for t in res), len(blocks), sum(b <= 15 for b in blocks),
             sum(b < 16 for b in blocks)]])


if __name__ == "__main__":
    main()
