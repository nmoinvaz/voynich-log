**supported**

# T1147: replay of T465

T465's committed script, run unchanged with its own seeds, reproduces its four output files
byte for byte. Every number in the F562 findings row matches.

The verdict covers reproduction only. T465's own result stays control-failed.

## Commands

See [plan.md](plan.md). Full replay, no subset, one process at nice 10, stdlib only,
Python 3.14.7. No script edits, no path patches, no wrapper.

| Mode | Exit | Wall time (s) |
|---|---:|---:|
| describe | 0 | 0.18 |
| pool | 0 | 0.19 |
| run | 0 | 6.13 |

## Files

| File | `cmp` with results/t465 |
|---|---|
| layout.json | identical |
| t465.json | identical |
| run.log | identical |
| positive_control.svg | identical |

## Numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Relabelings per quire D, E, F, G, H, Q | 4, 6, 12, 4, 2, 2 | 4, 6, 12, 4, 2, 2 | yes |
| Pooled relabelings | 4,608 | 4,608 | yes |
| Bifolios with text in mixed quires | 20 | 20 | yes |
| Positive-control pool | "about 25" | 23 | yes (approximate) |
| Detected at f = 0, 1, 2% (of 20) | 0, 0, 0 | 0, 0, 0 | yes |
| Detected at f = 5% | 0 | 0 | yes |
| Detected at f = 10, 20% | 0, 0 | 0, 0 | yes |
| Detected at f = 40% | 8 | 8 | yes |
| Median p, f = 0 to 2% | 0.63889 | 0.63889 | yes |
| Median p, f = 5, 10, 20, 40% | 0.59028, 0.52083, 0.28472, 0.02083 | same | yes |
| Negative below .05 (of 20) | 3 | 3 | yes |
| Exploratory negative below .05 (of 200) | 9 | 9 | yes |
| Controls pass | False | False | yes |
| Quires where hand equals language | 5 of 6, F the exception | same, from layout.json | yes |

## Not replayed

`results/t465/t465_run1_buggy.json` and `run1_buggy_control.log` come from an earlier script
version that was never committed (the script has one commit, 1d153dfe). No findings number
rests on them.

## Where the old text disagrees with the data

Neither point changes a number, the F562 row or the verdict.

1. `results/t465/plan.md:38` says hands 2, 3 and 5 are Currier B. In quire H the hand-3 pages
   f58r and f58v are `$L=A` (f65r and f65v have no `$L`). Hand and language still coincide in H,
   as A against B, so "5 of 6" holds.
2. `results/t465/plan.md:16` says the pages of all 20 bifolios carry one hand. This holds only
   after pages without paragraph text are dropped: f57v is `$H=1` on the f57/f66 sheet, whose
   other pages are hand 5.
