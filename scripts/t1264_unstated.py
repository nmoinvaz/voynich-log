#!/usr/bin/env python3
"""The steps the reviewed plan left to its code, each put back to phase A's reading. Usage: OUT.csv"""
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1264_phaseb as B  # noqa: E402  (installs the reviewed conventions into R)
import t1264_recount as R  # noqa: E402

BLOCKS = 5
HANDS = "123"
STEPS = [
    ("glyphs", "scripts/song_check.py:22 (via scripts/vx.py:75)",
     "cth, ckh, cph, cfh, ch, sh are single glyphs", "one EVA letter is one glyph"),
    ("drop", "scripts/t130_133.py:20; scripts/t414_load.py:31",
     "a word holding ?, @ or ' is dropped and its neighbors become adjacent",
     "the word is kept; a junction with ? is dropped"),
    ("start", "scripts/t130_133.py:18; scripts/t325_oddity_screen.py:30",
     "a paragraph starts at <%>, at an @ locus or at a new page", "it starts at <%> or after <$> or a new page"),
    ("places", "scripts/t325_oddity_screen.py:36", "place in line: first, second, mid, last",
     "first, inner, last"),
    ("null", "scripts/t327_oddity_screen2.py:21; scripts/t325_oddity_screen.py:74-83; scripts/t719_halves.py:201-223",
     "only the second word of a pair is permuted, within line and place class, with a swap against self pairs",
     "all inner words of a line are permuted among the inner slots"),
]


def values(off):
    for key in B.ON:
        B.ON[key] = key != off
    out = {}
    for reading in R.FILES:
        lines = B.parse(reading)
        exact = R.run_exact({r: B.parse(r) for r in R.FILES})
        got = {k: [] for k in ("junctions", "O", "E", "O/E", "MI z", "same z")}
        for hand in HANDS:
            cell = R.Cell([ln for ln in lines if R.in_cell(ln, hand)])
            rng = random.Random(f"t1264|{reading}|{hand}|unstated")
            blocks = [R.screen(cell, cell.F, cell.L, list(cell.orders(rng, R.PERMS))) for _ in range(BLOCKS)]
            v = exact[f"{reading}|{hand}"]
            for k, x in zip(got, (str(v["junctions"]), str(v["O"]), f"{v['E']:.1f}", f"{v['OE']:.3f}",
                                  f"{sum(b[0] for b in blocks) / BLOCKS:.1f}",
                                  f"{sum(b[1] for b in blocks) / BLOCKS:.1f}")):
                got[k].append(x)
        out[reading] = {k: "/".join(v) for k, v in got.items()}
    return out


def interval_effect():
    for key in B.ON:
        B.ON[key] = True
    lines = {r: B.parse(r) for r in R.FILES}
    theirs = R.run_boot(lines)
    R.interval = lambda v: (R.percentile(v, 0.025), R.percentile(v, 0.975))
    mine = R.run_boot(lines)
    R.interval = B.interval
    return {r: max(abs(theirs[r][k]["draws"][i][0] - mine[r][k]["draws"][i][0])
                   for k in theirs[r] for i in (0, 1)) for r in R.FILES}


def main():
    base = values(None)
    rows = []
    for name, where, theirs, own in STEPS:
        other = values(name)
        for reading in R.FILES:
            rows.append([name, where, theirs, own, reading] +
                        [v if v == other[reading][k] else f"{v} (own reading {other[reading][k]})"
                         for k, v in base[reading].items()])
    for reading, gap in interval_effect().items():
        rows.append(["interval", "scripts/t719_halves.py:256", "sorted draws 50 and 1949 of 2,000 (from 0)",
                     "linear-interpolated percentiles", reading, f"largest move of an interval end {gap:.4f}",
                     "", "", "", "", ""])
    with open(sys.argv[1], "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["step", "t719_code", "t719_choice", "own_reading", "reading"] +
                   [f"{k} hands 1/2/3" for k in ("junctions", "O", "E", "O/E", "MI z", "same z")])
        w.writerows(rows)


if __name__ == "__main__":
    main()
