# T1525: recount of T065 (issue #1128)

## Verdict: supported

All 16 deciding values match and the call follows: both traits are text-wide,
so T065's hypothesis stays refuted. No hand's value is under 30% of another's
among hands 1 to 3 (smallest over largest: edge MI 0.50, neighbor-relative
0.71). Hands 4 and 5 are under 2,000 words.

| Hand | Words, T065 = recount | Edge MI excess, T065 / recount | Neighbor excess %, T065 / recount |
|---|---:|---:|---:|
| 1 | 10,481 | 0.117 / 0.116 | 2.3 / 2.55 |
| 2 | 10,796 | 0.227 / 0.226 | 3.3 / 3.31 |
| 3 | 11,705 | 0.235 / 0.234 | 2.2 / 2.36 |
| 4 | 504 | 0.120 / 0.129 | 1.4 / 1.63 |
| 5 | 873 | 0.143 / 0.133 | 2.9 / 2.58 |

The recount column uses 200 draws of its own. With the reviewed code's five
seeds, taken after reading it, all ten values equal T065's at the printed
digits (judged.csv, columns ending seeds0to4).

## Loader

The logged word counts need the loader as it ran when logged, which deletes
letters inside {...}. That loader judges. With the braces kept, as the
committed reader does, the word counts are 10447, 10773, 11685, 502 and 871.
The excesses move by no more than 0.25 points and the call is the same
(checks.csv, column kept_braces).

## Failing checks (none deciding)

| Row | T065 (results/t065.md, F060) | Recount | Why |
|---|---|---|---|
| F060_mi_range | 0.12 to 0.24 | 0.12 to 0.23 | the top value is 0.2344 on 200 draws and 0.2353 on seeds 0 to 4 |
| F060_near_range_pct | 1.4 to 3.3 | 1.6 to 3.3 | hand 4 is 1.63 on 200 draws and 1.43 on seeds 0 to 4 |

plan.md set "printed digits" for these two ranges. That is too tight for a
value that depends on draws. The tolerance is unchanged and they are reported
as failing. The bound used for "doubles" (ratio rounds to 2) is the same
reading; plan.md named the check but not the bound.

## Unstated steps

Listed with effects in unstated.csv. toggles.csv changes one step at a time.
It is exploratory.

The blind first pass (blind.csv, commit db8e8266) used all loci, kept braces,
glyph edit distance, pairs within a line and a search running across pages.
Its word counts did not match (10926, 11128, 11708, 3570, 925).

## Text slips

- tasks.csv:66, T065 row: "( in ZL)" has lost "$H".
- findings.csv:61, F060: "tracking the A/B language rather than the hand" does
  not follow from the table. Hand 5 is all B and reads +0.143, nearer hand 1
  (A, +0.117) than hands 2 and 3 (+0.227, +0.235). Hand 5 has only 873 words.
- findings.csv:61, F060: hands 2 and 3 are called B. Hand 3 is mostly B but
  also has A and unmarked lines, as results/t065.md:5 shows with "?AB".

results/t065.md holds only the table.

## Runs

Python 3.14 standard library, one process at nice -n 10. ZL3b-n.txt is
~/Source/voynich-log/dl/ivtff/ZL3b-n.txt (SHA-256 starts bf5b6d4a).
Z stands for that path and OUT for a fresh folder.

| Command | Exit |
|---|---:|
| `python3.14 -B -I scripts/t1525_recount.py Z > blind.csv` (twice) | 0, 0 |
| `python3.14 -B -s scripts/t1525_judged.py Z OUT` (twice) | 0, 0 |
| `python3.14 -B -s scripts/t1525_toggles.py Z > toggles.csv` (twice) | 0, 0 |

Each pair of outputs is byte-identical under cmp. No value depends on set
order. A first judged run, not committed, kept glyph edit distance; it passed
the same deciding rows but did not reproduce the neighbor values on seeds 0 to
4, which led to the edit distance convention above.
