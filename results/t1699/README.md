# T1699: do twin forms agree along a stretch of the line?

Issue #1303. **Verdict: control-failed.** The power forecast missed its bar on `ZL3b`. No control was
run, nothing was scored and no agreement between words was computed on `ZL3b`, `IT2a` or `GC2a`.

The planted line state (SD .6 log-odds) gives an excess of only .65 to .68 points of units, and the
test finds it in about one copy in five. The test needs an SD of about 1.2, which plants 1.8 points.

## Deciding values

| Value | Bar | `ZL3b` (decides) | `IT2a` | `GC2a` |
|---|---|---|---|---|
| Deciding units, distances 2 to 4 | none | 5,764 | 5,784 | 5,765 |
| **Planted copies with p < .01, of 1,000** | ≥ 970 | **216** | 239 | 232 |
| Planted mean excess, points of units | none | +.65 | +.68 | +.67 |
| Unplanted copies with p < .01 (< .05) | not deciding | 7 (47) | 13 (44) | 10 (52) |
| SD that gives 97% | none | 1.22 | 1.21 | 1.17 |
| Excess planted at that SD, points | none | +1.78 | +1.81 | +1.80 |
| Copies with p < .01 at that SD | none | 970 | 969 | 969 |

The unplanted copies sit near their nominal rates, so the test itself looks calibrated. It is weak at
this size, not wrong.

The reported SD is the last midpoint of the bisection, which lands a copy under 970 for `IT2a` and
`GC2a`.

## Why: the strata are too thin to hold the lean

Added after the forecast failed, from counts only (`t1699_why.py`, 200 copies). Not deciding.

The same SD .6 plant, `ZL3b`, under three strata:

| Strata | Count | Tokens free to change | Units with both words free | Planted excess | Copies p < .01 |
|---|---|---|---|---|---|
| twin x page x third (planned) | 8,349 | 6,936 of 15,742 | 1,461 of 5,764 | +.63 | 44 of 200 |
| twin x page | 4,998 | 10,543 | 3,182 | +1.30 | 114 of 200 |
| twin | 64 | 15,742 | 5,764 | +2.97 | 198 of 200 |

A token is not free when every token in its stratum takes the same form. A copy keeps each stratum's
counts, and there are about two tokens to a stratum, so most of the lean has nowhere to go. The plant
reaches its full size only when page and place are not held, which is not a test of this question.
`IT2a` and `GC2a` read the same (`why_*.json`).

Dropping the thirds would not be enough: twin x page still finds under 60% of copies.

## For a follow-up

T1693 found +2.41 and +2.08 points at distances 2 and 3 in `IT2a` (exploratory). Both are above the
+1.8 that an SD of 1.2 plants here. A new task that sizes its plant in points of excess might have the
power this one lacks. That is a new rule, not a change to this one. Neither this task nor T1693 computed any
agreement on `ZL3b`, so it could still decide such a task.

## Unit counts

Units are two words of different twins of one pair, no drawing gap between. `ZL3b`:

| Distance | 1 | 2 | 3 | 4 | 5 | 6 | adjacent lines |
|---|---|---|---|---|---|---|---|
| Units | 2,462 | 2,414 | 1,869 | 1,481 | 1,111 | 778 | 2,249 |
| Same-twin pairs left out | 442 | 403 | 307 | 229 | 159 | 116 | 355 |

Per pair and per Currier language, and for the other two files, see `counts_*.json`.

## Commands

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

| Command | Exit |
|---|---|
| `python3.14 -B -s scripts/t1699.py check <dl>`, first run | 1 |
| the same, after the fix | 0 |
| `bash scripts/t1699_phase.sh <dl> counts forecast` | 0 |
| `python3.14 -B -s scripts/t1699_why.py <file> <dl>`, per file | 0 |
| `bash scripts/t1699_repeat.sh <dl> <scratch>` | 0 |

The first `check` failed on three units missing from the hand-written answer for the toy text. The
answer was corrected, not the builder, before the plan was committed.

Order of commits: plan, then counts with forecast, then the diagnosis.

All 45 reruns (counts, forecast and diagnosis, 3 files, `PYTHONHASHSEED` 0 to 4) match the committed JSON
byte for byte, so there is no spread across hash seeds.

## What the plan got wrong

* Its command list does not name `t1699_why.py`, written after the forecast. `control` and `score`
  never ran. No bar, unit or statistic changed.
* It did not foresee that keeping each stratum's counts would shrink the plant this far. The plant
  follows the plan and the issue's "label-permuted copies". The other reading, drawing each token on
  its own without keeping counts, was not run.

No graph: nothing was scored.
