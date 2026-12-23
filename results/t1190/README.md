# supported

T807 replays exactly. Its three scripts, unchanged, give all 15 CSV files byte for byte, and all
38 compared numbers from `results/t807/README.md` and F897 match. No replayed file differs. No
rounding slip was found. Full scope, no subset.

This holds on the frozen ledger that T807 names (`48fab421`, 894 findings). On current
origin/main, `t807_findings.py` stops at its own ledger-size check (894 expected, 1,265 present; `ValueError: snapshot`,
`scripts/t807_findings.py:212`), so `counts.csv`, `flagged.csv`, `inventory.csv` and `scripts.csv`
cannot be rebuilt there without changing the script. The other 11 files are byte-identical on
current origin/main too. The plan declared both trees before any output.

## Commands and exit codes

    export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
    nice -n 10 gtimeout 3000 uv run -q --no-project --with numpy python -I -B \
      <tree>/scripts/t807_<name>.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible \
      scripts ~/Source/voynich-log/dl [fault]

| Tree | Script | Final argument | Exit | Seconds | Outcome |
|---|---|---|---:|---:|---|
| frozen | branches | | 0 | 1 | scored |
| frozen | units | | 0 | 253 | scored |
| frozen | findings | | 0 | 19 | scored |
| copy of frozen | branches | original | 1 | 1 | `original all loci`, as expected |
| copy of frozen | branches | branch | 1 | 1 | `branch`, as expected |
| copy of frozen | units | glyph | 1 | 0 | `glyph check`, as expected |
| copy of frozen | findings | union | 1 | 0 | `overlap`, as expected |
| copy of frozen | findings | cut | 1 | 1 | `strict threshold`, as expected |
| current | branches | | 0 | 2 | not scored |
| current | units | | 0 | 249 | not scored |
| current | findings | | 1 | 23 | `snapshot`, not scored |

Each tree is a `git archive` copy under `/private/tmp` (see `plan.md`). No script was patched, no
wrapper was used and no solver was built. `scripts/t1190_compare.py <replayed folder>
results/t807 <branches log>` makes the tables below.

Replayed files over 100 kB are not committed; `replay/texts.sha256` lists them, and all six
hashes equal those of the committed files in `results/t807`. The rest are in `replay/`, with
logs in `replay/logs/`.

## Files

| File | Bytes | Identical |
|---|---:|---|
| base_braceless.csv | 7,632 | yes |
| base_normal.csv | 6,836 | yes |
| base_pages.csv | 237 | yes |
| branches.csv | 418,212 | yes |
| counts.csv | 308,654 | yes |
| events_braceless.csv | 1,205,884 | yes |
| events_normal.csv | 1,155,476 | yes |
| events_pages.csv | 74,661 | yes |
| flagged.csv | 4,728 | yes |
| gate.csv | 131 | yes |
| inventory.csv | 100,480 | yes |
| positions.csv | 2,086 | yes |
| scripts.csv | 46,552 | yes |
| sources.csv | 2,536 | yes |
| units.csv | 360,471 | yes |

Extra replayed files: none

## Numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| gate: original all loci | 658 728 failed | 658 728 failed | yes |
| gate: lowercase first branch | 658 658 pass | 658 658 pass | yes |
| gate: expanded inventory | 728 728 pass | 728 728 pass | yes |
| bracket loci, two-choice, three-choice groups | 728 814 3 | 728 814 3 | yes |
| single changes tried | 820 | 820 | yes |
| vx, T130, T328 lines | 4118 4118 4023 | 4118 4118 4023 | yes |
| position: all | 809/39,020 2.07% | 809/39,020 2.07% | yes |
| position: paragraph text | 650/35,069 1.85% | 650/35,069 1.85% | yes |
| position: line first | 107/4,130 2.59% | 107/4,130 2.59% | yes |
| position: line last | 138/4,130 3.34% | 138/4,130 3.34% | yes |
| position: before gap | 21/746 2.82% | 21/746 2.82% | yes |
| position: after gap | 16/746 2.14% | 16/746 2.14% | yes |
| position: either side | 33/1,411 2.34% | 33/1,411 2.34% | yes |
| position: paragraph head | 18/740 2.43% | 18/740 2.43% | yes |
| position: head including @ | 18/744 2.42% | 18/744 2.42% | yes |
| position: label | 70/1,199 5.84% | 70/1,199 5.84% | yes |
| A/B paragraph tokens | 571/34,190 1.67% | 571/34,190 1.67% | yes |
| line-opening words | 103/4,023 2.56% | 103/4,023 2.56% | yes |
| line-opening glyphs | 30/4,023 0.75% | 30/4,023 0.75% | yes |
| paired opening words | 166/3,311 5.01% | 166/3,311 5.01% | yes |
| paired opening glyphs | 49/3,311 1.48% | 49/3,311 1.48% | yes |
| T679 later-line words | 37/624 5.93% | 37/624 5.93% | yes |
| label spellings | 59/1,159 5.09% | 59/1,159 5.09% | yes |
| T409 label closers | 13/1,072 1.21% | 13/1,072 1.21% | yes |
| T294 paragraph edges | 23/225 10.22% | 23/225 10.22% | yes |
| T294 full sides | 47/225 20.89% | 47/225 20.89% | yes |
| T294 quire joins | 6/17 35.29% | 6/17 35.29% | yes |
| T790 pooled windows | 1,029/17,512 5.88% | 1,029/17,512 5.88% | yes |
| T790/T799 B windows | 503/9,425 5.34% | 503/9,425 5.34% | yes |
| T782 plant pairs | 14/14 100.00% | 14/14 100.00% | yes |
| T789 literal pairs | 13/13 100.00% | 13/13 100.00% | yes |
| T789 no-arum pairs | 12/12 100.00% | 12/12 100.00% | yes |
| T409 category changes, losses, gains | 4 9 8 | 4 9 8 | yes |
| findings: named frame, screen only, none, total | 221 570 103 894 | 221 570 103 894 | yes |
| findings with any flag | 32 | 32 | yes |
| findings flagged on input or page-input rows | F296 F373 F763 F874 F880 F884 F893 | F296 F373 F763 F874 F880 F884 F893 | yes |
| F373 flagged input | B section-H-last | B section-H-last | yes |
| A/B word positions of third choices also in second | 3 of 3 | 3 of 3 | yes |

Compared: 38 mismatches: 0
