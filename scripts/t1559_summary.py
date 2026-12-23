"""One row per run of t1559_recount.py. Usage: OUT"""
import csv
import json
import sys
from pathlib import Path

RUNS = ["blind", "reviewed"] + [
    f"without_{step}" for step in ("seed", "cumulative", "sample", "percentile", "shared", "nearest")
]


def main():
    out = Path(sys.argv[1])
    with open(out / "steps.csv", "w", newline="") as handle:
        rows = csv.writer(handle, lineterminator="\n")
        rows.writerow(
            "run control1_median control1_share_lt_.3 control2_median control2_share_ge_.6 "
            "control2_block10 word_median control1 control2".split()
        )
        for name in RUNS:
            d = json.loads((out / name / "counts.json").read_text())
            shuffle, line, word = d["shuffle"], d["planted_line"], d["planted_word"]
            rows.writerow(
                [
                    name,
                    f"{shuffle['median']['value']:+.3f}",
                    f"{shuffle['abs_lt_.3']['value']:.3f}",
                    f"{line['median']['value']:+.3f}",
                    f"{line['ge_.6']['value']:.3f}",
                    f"{line['mean_edge_by_block'][9]['value']:+.3f}",
                    f"{word['median']['value']:+.3f}",
                    "pass" if shuffle["abs_lt_.3"]["value"] >= .9 else "fail",
                    "pass" if line["median"]["value"] >= .6 else "fail",
                ]
            )
    print((out / "steps.csv").read_text(), end="")


if __name__ == "__main__":
    main()
