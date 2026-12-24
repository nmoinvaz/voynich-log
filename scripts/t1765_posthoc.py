"""Chosen after the control failed, so it decides nothing: which pairs carry the control comparisons.

usage: t1765_posthoc.py DL_DIR OUT_DIR
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import t1765_run as run  # noqa: E402


def main():
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    s = run.base.Setup(dl, merge=True)
    rows = [("latin~italian", *r) for r in run.top_pairs(run.compare(s.languages()[1], s.size, [run.LANGUAGE])[1])]
    for name in s.pairs:
        rows += [("~".join(name), *r) for r in run.top_pairs(run.compare(s.writers, s.size, [name])[1])]
    run.base.write_rows(out / "posthoc_top_pairs.csv", rows,
                        header=("comparison", "pair", "mean_term_bits", "share_of_mean_JS", "draws_in_top10"))


if __name__ == "__main__":
    main()
