"""Undo one unstated rule at a time and report how the sample and counts move."""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import t1596_census as census
import t1596_replay as replay
from t1596_lib import interlinear
from t1596_sample import gate, glyph_map

root, dl = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
out = root / "results/t1596"


def barrier(path):
    """Keep each 1998 drawing break as a unit, so no match can cross it."""
    for folio, locus, reader, units, cuts, raw in interlinear(path):
        breaks = {k for k, v in cuts.items() if set(v) & {"-", "="} and 0 < k < len(units)}
        new, moved = [], {}
        for index in range(len(units) + 1):
            if index in breaks:
                new.append("#")
            if index in cuts:
                moved[len(new)] = cuts[index]
            if index < len(units):
                new.append(units[index])
        yield folio, locus, reader, new, moved, raw


def measure(name, rule):
    lines = replay.build(root, dl, rule)
    missed = sum(str(want) != str(got) for _n, want, got in gate(lines))
    sites, per_witness = census.search(lines, dl)
    counts = {r["witness"]: r for r in census.tally(sites, per_witness)[1]}
    old, first = counts["1998"], counts["1b"]
    return (name, len(lines), sum(len(l["shared"]) for l in lines), len(sites), missed,
            old["shared_C"], old["shared_known"], old["all_C"], old["all_known"],
            first["shared_C"], first["all_C"])


def main():
    census.control()
    derived = glyph_map(out / "v101_map.csv")
    rows = [
        measure("T744 rules", {}),
        measure("glyph table derived from the data", {"table": derived}),
        measure("words may hold any character but ?", {"pattern": "[^?]+"}),
        measure("characters instead of glyph units", {"glyph": re.compile(".")}),
        measure("Rosettes lines admitted", {"rosettes": True}),
    ]
    census.interlinear = barrier
    rows.append(measure("1998 drawing breaks block a match", {}))
    census.write(out / "effects.csv",
                 ["variant", "lines", "shared", "zl_commas", "gate_rows_missed", "1998_shared_C",
                  "1998_shared_known", "1998_all_C", "1998_all_known", "1b_shared_C", "1b_all_C"], rows)
    for row in rows:
        print(*row, sep=" | ")


if __name__ == "__main__":
    main()
