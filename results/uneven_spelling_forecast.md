# Planted-control forecast for uneven spellings (exploratory)

Command: `python3.14 -B -s scripts/uneven_spelling_forecast.py`, exit 0. Latin only, T1787's tokens, statistics, seeds and match bands (`scripts/t1787_lib.py`). A token keeps its main spelling with share p and otherwise takes one of n - 1 variants at random. Targets: Latin at p .7, n 4, seeds 2787 to 2791. No Voynich or other-language value was computed.

| setting | types | one-off share | link | targets matched |
|---|---:|---:|---:|---:|
| p .5, n 2 | 3708 | .6448 | .1342 | 2 of 5 |
| p .5, n 3 | 4182 | .6653 | .0800 | 0 of 5 |
| p .5, n 4 | 4501 | .6842 | .0577 | 0 of 5 |
| p .5, n 6 | 4880 | .7065 | .0499 | 0 of 5 |
| p .7, n 2 | 3623 | .6432 | .1563 | 0 of 5 |
| p .7, n 3 | 3934 | .6675 | .1296 | 5 of 5 |
| **p .7, n 4 (true)** | 4106 | .6740 | .1270 | 5 of 5 |
| p .7, n 6 | 4336 | .6970 | .1233 | 5 of 5 |
| p .9, n 2 to 6 | 3295 to 3497 | .6348 to .6683 | .2506 to .2608 | 0 of 5 |
| Latin as written | | | | 0 of 5 |

Seed spread at the true setting: types 57, one-off share .0074, link .017, against tolerances of 407, .03 and .032. The bands find the main-spelling share but do not separate n 3, 4 and 6 at p .7.
