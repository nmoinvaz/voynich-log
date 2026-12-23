# T1693: does the hand repeat the twin form it wrote in the previous word?

Issue #1296. **Verdict: refuted** (`IT2a`, deciding). `GC2a` (exploratory) reads the same.

Two neighboring words of the same twin pair agree in form 1.02 points more often than page and place
on the line give (p .0507, exact .0551). The bar for refuted is p above .05.

The margin is small. The data rule out a habit of 3 points, the size the test was built for. They do
not rule out one of 1 or 2 points: the 95% permutation band is ±1.23 points around the observed
+1.02.

![Excess agreement by distance](score.svg)

## Deciding values

| Value | Bar | `IT2a` (decides) | `GC2a` |
|---|---|---|---|
| Power forecast, copies with p < .01 | ≥ 970 of 1,000 | 991 | 981 |
| Planted copy rate `c` (excess .03) | none | .1418 | .1299 |
| Positive control, planted copies with p < .01 | ≥ 18 of 20 | 20 | 20 |
| Unplanted null arm, copies with p < .01 (< .05) | not deciding | 0 (3) of 20 | 0 (1) of 20 |
| Null calibration, p < .01 (< .05) of 1,000 | not deciding | 5 (38) | 5 (43) |
| Units at distance 1 | none | 2,482 | 2,319 |
| Agreements, observed / expected | none | 1,495 / 1,469.8 | 1,378 / 1,353.9 |
| Excess, points of units | none | +1.02 | +1.04 |
| **p** | < .01 supported, > .05 refuted | **.0507** | .0614 |
| Exact p (added after the score) | not deciding | .0551 | .0616 |
| Both words mid-line, excess / p | not deciding | +1.09 / .0511 | +1.16 / .0578 |

The seed 1693 draw for `IT2a` fell .0007 above the bar. The exact tail of the same permutation law,
which has no seed, is .0551, so the verdict does not hang on the seed.

## Distance and line break (not deciding)

`IT2a`, all pages. Excess in points of units, with p. No correction for the number of cells.

| Distance | pooled | ch/sh | o/qo | t/k |
|---|---|---|---|---|
| 1 | +1.02 (.058) | +2.60 (.063) | -0.80 (.81) | +2.31 (.009) |
| 2 | +2.41 (.0001) | +2.65 (.027) | +2.23 (.015) | +2.46 (.013) |
| 3 | +2.08 (.002) | +3.32 (.025) | +1.29 (.15) | +2.28 (.033) |
| line break | +0.11 (.56) | -10.62 (.91) | +2.45 (.38) | -0.60 (.67) |

The pooled distance 1 p here (.058) uses the cell's own random stream. The deciding one is above.

| Distance | Currier | pooled | ch/sh | o/qo | t/k |
|---|---|---|---|---|---|
| 1 | A | +2.63 (.028) | +4.63 (.010) | -0.23 (.63) | +0.97 (.46) |
| 1 | B | +0.79 (.13) | +0.83 (.42) | -0.84 (.81) | +2.38 (.011) |
| 2 | A | +1.73 (.12) | +2.31 (.12) | +0.80 (.49) | +1.10 (.51) |
| 2 | B | +2.49 (.0002) | +2.86 (.071) | +2.35 (.014) | +2.53 (.015) |
| 3 | A | +3.56 (.018) | +5.14 (.015) | -1.76 (.79) | +5.46 (.10) |
| 3 | B | +1.88 (.010) | +2.51 (.15) | +1.52 (.12) | +2.08 (.056) |
| line break | A | +4.35 (.43) | +5.52 (.83) | 0.00 (1) | +8.53 (.49) |
| line break | B | -0.85 (.67) | -22.59 (.96) | +2.76 (.39) | -2.47 (.79) |

The line break cells hold 3 to 69 units and say little.

The issue's reading was that a line state gives the same excess at each distance, while repeating the
last form falls with distance. The excess does not fall: it is +1.02, +2.41 and +2.08 at distances 1,
2 and 3 (`GC2a`: +1.03, +2.32, +1.96). That looks like something shared along a stretch of the page
rather than a copy of the last form. No test of the difference between distances was planned, and
thirds of a page do not say whether the stretch is a line or a paragraph. Both are open.

Full cells for both files are in `score_IT2a.json` and `score_GC2a.json`.

## Commands

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

| Command | Exit |
|---|---|
| `python3.14 -B -s scripts/t1693.py check <dl>`, first run | 1 |
| the same, after the fix | 0 |
| `bash scripts/t1693_phase.sh <dl> counts forecast` | 0 |
| `bash scripts/t1693_phase.sh <dl> control` | 0 |
| `bash scripts/t1693_phase.sh <dl> score` | 0 |
| `bash scripts/t1693_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1693_exact.py <dl>` | 0 |
| `python3.14 -B -s scripts/t1693_graph.py` | 0 |

The first `check` expected 22 `t/k` twins in `IT2a`, T1631's number. T1631 counted only free-standing
`t`. The T1600 rule used here also takes `cth`/`ckh`, which gives 24. The expected value was fixed
before the plan was committed. The twin rule did not change.

Order of commits: plan, then counts with forecast, then control, then score.

All 40 reruns (2 files, 4 phases, seeds 0 to 4) match the committed JSON byte for byte, so there is no
spread across hash seeds.

## What the plan got wrong

Its command list leaves out `t1693_phase.sh`, which ran the two files side by side, and the two
scripts written after the score (`t1693_exact.py`, `t1693_graph.py`). No bar, unit or statistic
changed.
