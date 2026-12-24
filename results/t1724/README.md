# T1724: is the page a unit of the twin lean, or does the lean run on across the page turn?

Issue #1330. Plan: [plan.md](plan.md), pushed as d5c3656a before any value it judges.

## Verdict: control-failed

The `IT2a` drift arm of the power forecast missed its bar: 943 of 1,000 planted copies gave
`p > .05`, against at least 950. No half-page lean of the manuscript was computed. The positive
control, the unplanted arm, the score and its breakdowns were not run.

So nothing here says whether the page is a unit of the lean.

## Deciding values (IT2a)

| Gate | Value | Bar | Result |
|---|---|---|---|
| Page effect, SD .6: copies with `p < .01` and `G > 0` | 1,000 of 1,000 | at least 970 | passed |
| Drift, lag-1 .5: copies with `p > .05` | 943 of 1,000 | at least 950 | **missed** |

`GC2a` (exploratory) met both: 1,000 and 960. An `IT2a` failure stops both files.

## Page SD that gives 97%

The page arm passed at SD .6, so the SD needed is below it. The smallest on a .05 grid is **.35**:
987 of 1,000 in `IT2a`, 989 in `GC2a`. At .30, 191 of 200 copies passed (95.5%).

No page SD would rescue the run. The drift arm has no page lean in it.

![Page-effect copies with p < .01 by the SD of the planted page lean](power.svg)

## Counts

| | IT2a | GC2a |
|---|---|---|
| Consecutive page pairs | 185 | 186 |
| Pairs with `V` at least 4 on A, B and C | 65 | 67 |
| of which Currier B | 57 | 60 |
| same leaf / facing / other | 35 / 24 / 6 | 38 / 23 / 6 |
| Twin tokens in the strata | 20,079 | 21,155 |

Top and bottom halves sum to T1701's page tokens and `E` on every page it scores.

## What the plan and the issue's rule got wrong

**The drift bar is the test's own size.** A test whose false positive rate is exactly .05 passes
"`p > .05` in at least 950 of 1,000" only 54% of the time. The bar came from the issue. The plan
should have computed those odds before it was pushed, and did not.

The observed 943 is a rate of 5.7%. An exact-size test gives 943 or fewer 17% of the time, so this
run does not show the swap null to be miscalibrated. It does not show it calibrated either. The bar
stands as written and the verdict is control-failed.

**The drift plant's SD was open.** The two readings differ:

| Reading | Copies with `p > .05`, IT2a | Deciding |
|---|---|---|
| Every half-page's lean has SD .6 | 943 of 1,000 | yes |
| The chain's step noise has SD .6 | 192 of 200 (96%) | no |

200 copies are too few to separate 96% from 94.3%.

**The page arm's pass depends on the plan's choice of one lean for all five classes.** With separate
leans per class, T1701's plant, the page arm would have missed 97%:

| Page plant | IT2a, `p < .01` and `G > 0` | GC2a | Deciding |
|---|---|---|---|
| One lean a page for all classes | 1,000 of 1,000 | 1,000 of 1,000 | yes |
| Separate lean per class | 168 of 200 (84%) | 183 of 200 (91.5%) | no |

The .35 above holds for the shared lean only.

**The plan searched only upward.** It gave no search for a page arm that passed, though the issue
asks for the SD on any failure. The downward search (`below_*.json`) was added after the forecast,
from counts alone. It changes no gate.

## For a later test

The manuscript's half-page leans are still unseen. A new task could set a drift bar under the
nominal size before running: at least 936 of 1,000 is passed by an exact-size test about 98% of the
time. It should also say which page plant decides.

## Commands

Python 3.14.10, standard library, `nice -n 10`, one process per file. `<dl>` is the repository's
`dl` folder.

| Command | Exit |
|---|---|
| `python3.14 -B -s scripts/t1724_run.py check` | 0 |
| `bash scripts/t1724_phase.sh cells <dl>` | 0, 0 |
| `bash scripts/t1724_phase.sh forecast <dl>` | 0, 0 |
| `bash scripts/t1724_phase.sh below <dl>` | 0, 0 |
| `bash scripts/t1724_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1724_graph.py` | 0 |

The repeat remade cells, forecast and the downward search under `PYTHONHASHSEED=1`. All six files
were byte-identical ([repeat.log](repeat.log)). No value depends on set order.
