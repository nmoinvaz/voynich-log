# T1746: does a page shift its run-length twins from its top half to its bottom half?

**Verdict: control-failed.** The power forecast missed its bar. A planted shift of .3 log-odds reached
p < .01 in 906 of 1,000 `IT2a` copies, where 970 were needed. So the manuscript was not scored: no
top-bottom difference of its twins has been computed, and the question is still open. The shift that
reaches 970 is .35.

Issue #1352. Method and rule: [plan.md](plan.md), pushed before any value it judges. No decoding.

## Deciding values

| Step | `IT2a` | `GC2a` (beside) | Bar | Result |
|---|---|---|---|---|
| Size check: no-shift copies with p < .01, of 1,000 | 7 | 7 | at most 20 | pass |
| Forecast: +.3 copies with p < .01 and `T` > 0, of 1,000 | 906 | 943 | at least 970 | **miss** |
| Positive control, 20 copies | not run | not run | at least 18 | - |
| Observed `T` and its p | not computed | not computed | < .01 supported, > .05 refuted | - |

Planned search after a missed forecast:

| File | Smallest grid shift that passes | Screen, of 200 | Confirm, of 1,000 |
|---|---|---|---|
| `IT2a` | .35 | 197 | 976 |
| `GC2a` | .35 | 198 | 985 |

.35 is the first step of the grid. The planted `T` averages .197 for a shift of .3 and .234 for .35
(`IT2a`), so the statistic reads about two thirds of the planted log-odds.

## What the halves hold

Counts only, with no longer form split by half.

| | `IT2a` | `GC2a` |
|---|---|---|
| Pages with a cell in both halves | 150 | 152 |
| Page-twin cells with a token in each half | 722 | 769 |
| Their tokens, top / bottom | 2,436 / 2,256 | 2,674 / 2,490 |
| All twin tokens, top / bottom / left out | 3,052 / 2,826 / 109 | 3,299 / 3,050 / 109 |
| Readable words per line, top / bottom | 9.08 / 8.38 | 9.46 / 8.80 |

## Not deciding

| Reading, copies with p < .01 | `IT2a` | `GC2a` |
|---|---|---|
| Shift .3, no page lean, of 200 | 188 | 191 |
| Add one half: no shift, of 200 | 0 | 2 |
| Add one half: shift .3, of 200 | 192 | 192 |
| Add one half: shift .3, of 1,000 (outside the plan) | 942 | 969 |

Page leans are not what costs the power: without them the rate is still under .97. The observed
readings the plan lists (`e` and `i` apart, Currier language, line length) were not computed.

## What the plan got wrong

* **The known weakness is small here.** The made-up cells gave a no-shift bias of -.05 to -.13. On
  the real token places the mean `T` of the no-shift copies is -.006 (`IT2a`) and -.005 (`GC2a`), and
  +.002 and -.002 under add one half. The made-up cells had every bottom half a third short. Real
  bottom halves are about 7% short.
* **The share correction cost power.** It was chosen against that bias. It gives 906 of 1,000 where
  add one half gives 942 (`IT2a`). Both miss 970, so the verdict does not depend on the choice. In
  `GC2a` add one half misses by one copy (969).

## Commands

Python 3.14.10, standard library, at most 2 processes at `nice -n 10`.

| Command | Exit |
|---|---|
| `python3.14 -B -s scripts/t1746.py check` | 0 |
| `bash scripts/t1746_phase.sh cells <dl>` | 0, 0 |
| `bash scripts/t1746_phase.sh size <dl>` | 0, 0 |
| `bash scripts/t1746_phase.sh forecast <dl>` | 0, 0 |
| `bash scripts/t1746_after.sh <dl>` (search, then `t1746_half.py`) | 0, 0, 0, 0 |
| `bash scripts/t1746_repeat.sh <dl> <scratch>` | 0 |

The first run used `PYTHONHASHSEED=0`. The repeat remade all 10 outputs under seed 1, and the two cell
files again under 2, 3 and 4. All 16 comparisons are byte-identical.

The first run of `check` exited 1: the self-test's made-up lines all had one length, so the line-length
correlation divided by zero. It was fixed before the scripts were committed and before any manuscript
file was read.

No graph: no manuscript value was computed, and the forecast is the tables above.

## Files

| File | Holds |
|---|---|
| `cells_*.json` | tokens per page, twin and half |
| `size_*.json` | 1,000 no-shift copies |
| `forecast_*.json` | 1,000 shifted copies, and the other readings on 200 |
| `search_*.json` | the shift that reaches 970 |
| `half_*.json` | add one half on 1,000 shifted copies (outside the plan) |
