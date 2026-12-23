"""One convention changed at a time. Usage: t967_unstated.py DL OUTDIR"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I leaves it off
import t967_recount as recount

FULL = {  # with shuffles
    "first_recount": recount.DEFAULTS,
    "reviewed_but_all_pages": dict(recount.REVIEWED, folio="any"),
    "reviewed_but_file_order": dict(recount.REVIEWED, order="file"),
    "reviewed_but_pooled_all": dict(recount.REVIEWED, pooled="all"),
}
OBSERVED = {  # N only
    "lowercase": {"lower": True},
    "apostrophe_strip": {"apostrophe": "strip"},
    "second_alternative": {"alternative": 1},
    "no_drawing_gaps": {"gaps": False},
    "comma_joins": {"comma": False},
    "ties_alphabetical": {"ties": "alpha"},
    "place_from_one": {"place_base": 1},
}


def main(dl, out):
    recount.below_normal()
    variants = [(name, opt, recount.NSHUFFLE) for name, opt in FULL.items()]
    variants += [(name, dict(recount.REVIEWED, **change), 0) for name, change in OBSERVED.items()]
    header = ["variant", "reading", "tokens", "lines", "N", "shuffle_mean", "shuffle_sd", "z"]
    rows = []
    for variant, opt, count in variants:
        for reading, name in recount.READINGS:
            row, _ = recount.recount(os.path.join(dl, "ivtff", name), reading, opt, count)
            row["variant"] = variant
            rows.append([row.get(k, "") for k in header])
            print(variant, reading, row["N"], row.get("z", ""), flush=True)
    recount.write_csv(os.path.join(out, "unstated.csv"), header, rows)


if __name__ == "__main__":
    main(*sys.argv[1:3])
