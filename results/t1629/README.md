# T1629: T1622's grille with a table sized to the Voynich's vocabulary

**Verdict: control-failed.** The question is not answered. The larger table reaches Currier B's vocabulary
but still gives too few twin pairs: 8 of 20 planted tables have the 5 needed, and the bar is 18. The
manuscript comparison was not scored. Rule and choices: [plan.md](plan.md).

## Deciding values

| Value | Measured | Bar | Result |
|---|---:|---:|---|
| Planted tables passing ch/sh, reset | 8 of 20 | at least 18 | **misses** |
| Planted tables with 5 or more twin pairs | 8 of 20 | at least 18 | **misses** |
| Same texts shuffled within lines, passing ch/sh | 1 of 20 | at most 1 | meets |

| ch/sh over 20 tables | Planted min / median / max | Shuffled min / median / max |
|---|---|---|
| D | +0.232 / +0.265 / +0.292 | -0.034 / -0.004 / +0.054 |
| Null 99th percentile | 0.046 / 0.054 / 0.063 | 0.049 / 0.054 / 0.064 |
| Twin pairs | 3 / 4 / 6 | 3 / 4 / 6 |

## Table size

The [pilot](pilot.md) chose **1,600 rows x 13 columns** (20,800 cells), 40 times T1622's table. Its median
reset text has 3,784.5 distinct words against Currier B's 4,205.

![ch/sh twin pairs per planted text at 40 and 1,600 rows](control.svg)

## Why it failed (exploratory)

The vocabulary grew about tenfold, from T1622's 346 to 382 distinct words per table to a median of 3,781
in the planted texts. The median twin pair count went from 3 to 4. Currier B has 11.

The tables hold a median of 78 `ch` words whose `sh` twin is also in the table. Only 3 to 6 pairs have
both words 30 or more times mid-line, T1600's threshold for a twin pair.

The plant is not the cause. Before the `ch` cells move right, 10 of 20 of the same tables have 5 or more
pairs, still short of 18. Counts per table are in [cause.md](cause.md).

## What the plan got wrong

**The premise did not hold.** The issue and plan took vocabulary size to be what limited the twin pairs.
Matching it did not give enough.

**The 5-pair floor.** Two readings:

| Reading | Planted passing | Control |
|---|---:|---|
| As the issue and plan say: 5 twin pairs and the three checks | 8 of 20 | misses |
| The three checks alone, no floor (read after the result) | 20 of 20 | would pass |

The floor was fixed before the run, so the first reading decides. The second changes nothing.

**The pilot landed exactly on its bar.** 90% of 4,205 is 3,784.5, and the median at 1,600 rows is 3,784.5.
Two readings:

| Reading | Size |
|---|---|
| Median at least 90% of the target (the plan) | 1,600 rows |
| Median more than 90% | a larger size, at least 1,640 rows; not computed |

The plan's wording was fixed before the pilot, so 1,600 rows stands.

**The plant is much stronger than what it stands for.** Planted D is +0.23 to +0.29, against +0.064 in
Currier B. The null 99th percentile of the generated texts is 0.046 to 0.064, so even with enough twin
pairs a drift of Currier B's size would sit at or barely above it. Passing this control would not have
shown that the test can see such a drift.

## Not measured

- No 200-table reset or flow run. There is no share of tables reproducing the drift, no D distribution
  and no share with matching signs.
- o/qo and t/k were not measured at all.
- Nothing here counts for or against Rugg's proposal. The table, grille and split are T1622's and this
  task's choices, not Rugg's, and the paper was not read.

A new test would need a statistic that does not rest on frequent twin words, fixed before any table is
scored.

## Departures from the plan

- `t1629_measure.sh` was never run. `t1629.py measure` refuses after a failed control.
- `t1629_repeat.sh` remakes the pilot, control and cause counts only, since there are no other outputs.
- `t1629_cause.py` and `t1629_graph.py` were added after the verdict.

## Commands

From the repository root, `nice -n 10`, Python 3.14 standard library, one process at a time. `<dl>` is the
download folder.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1629.py check` | 0 |
| `python3.14 -B -s scripts/t1629.py pilot <dl>` | 0 |
| `python3.14 -B -s scripts/t1629.py time <dl>` (2.6 s per table) | 0 |
| `python3.14 -B -s scripts/t1629.py control <dl>` | 0 |
| `python3.14 -B -s scripts/t1629_cause.py <dl>` | 0 |
| `python3.14 -B -s scripts/t1629_graph.py` | 0 |
| `bash scripts/t1629_repeat.sh <dl> <scratch>` | 0 |

The pilot, time, control, cause and graph commands ran under `PYTHONHASHSEED=0`. The last command remakes
`pilot.json`, `pilot.md`, `control.json`, `control.md`, `cause.json` and `cause.md` under
`PYTHONHASHSEED=1`. All six are byte-identical. No value depends on set order.
