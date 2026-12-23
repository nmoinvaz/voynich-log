# T1622: does a grille moved over one table make the line drift?

**Verdict: control-failed.** The question is not answered. A table built to put `ch` words on the right
reproduced the ch/sh drift in 4 of 20 cases, where the rule needs 18. The 200-table runs were not made.
Rule and choices: [plan.md](plan.md).

## Deciding values

| Control | Measured | Bar | Result |
|---|---:|---:|---|
| Planted tables passing ch/sh, reset | 4 of 20 | at least 18 | **misses** |
| Same texts shuffled within lines, passing ch/sh | 0 of 20 | at most 1 | meets |

| ch/sh over 20 tables | Planted min / median / max | Shuffled min / median / max |
|---|---|---|
| D | +0.128 / +0.253 / +0.604 | -0.041 / -0.007 / +0.067 |
| Twin pairs | 1 / 3 / 6 | 1 / 3 / 6 |

D is above the text's null 99th percentile (0.037 to 0.102) in all 20 planted texts and no shuffled one.

![ch/sh D minus the null 99th percentile against twin pair count, planted and shuffled](control.svg)

## Why it failed (exploratory)

A pair needs 5 twin pairs to pass, T1607's floor. Sixteen planted texts have 1 to 4. A table of 40 rows
and 13 cells gives only 346 to 382 distinct words, so few `ch` words have their `sh` twin in it. Currier B
has 4,205 word types and 11 ch/sh twin pairs. Counts per table are in [cause.md](cause.md).

## What the plan got wrong

The plan kept the 5-pair floor without asking whether a 520-cell table can reach it. The two readings:

| Reading | Planted passing | Control |
|---|---:|---|
| As planned: 5 twin pairs and the three checks | 4 of 20 | misses |
| The three checks alone, no floor (read after the result) | 19 of 20 | would pass |

The floor was fixed before the run, so the first reading decides. The second was counted afterwards and
changes nothing.

The plant is also much stronger than what it stands for. Planted D is +0.13 to +0.60, against +0.064 in
Currier B. Passing this control would not have shown that the test sees a drift of the Voynich's size.

## Not measured

- No reset or flow table was run. There is no share of tables reproducing the drift, no D distribution
  and no share with matching signs.
- o/qo and t/k were not measured at all.
- Nothing here counts for or against Rugg's proposal. The table, grille and split are this task's choices,
  not Rugg's, and the paper was not read.

A new test would need texts with more twin pairs, or a statistic that needs no twins, fixed before any
table is scored.

## Departures from the plan

- `t1622_repeat.sh` remakes the control and the cause counts only, since there are no other outputs.
- `t1622_measure.sh` was never run. `t1622.py measure` refuses after a failed control.
- `t1622_cause.py` and `t1622_graph.py` were added after the verdict.

## Commands

From the repository root, `nice -n 10`, Python 3.14 standard library, one process at a time. `<dl>` is the
download folder.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1622.py check` | 0 |
| `python3.14 -B -s scripts/t1622.py time <dl>` (3.1 s per table) | 0 |
| `python3.14 -B -s scripts/t1622.py control <dl>` | 0 |
| `python3.14 -B -s scripts/t1622_cause.py <dl>` | 0 |
| `python3.14 -B -s scripts/t1622_graph.py` | 0 |
| `bash scripts/t1622_repeat.sh <dl> <scratch>` | 0 |

The last command remakes `control.json`, `control.md`, `cause.json` and `cause.md` under
`PYTHONHASHSEED=1`. All four are byte-identical.
