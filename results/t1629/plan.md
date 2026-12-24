# T1629 plan: T1622's grille with a table sized to the Voynich's vocabulary

Issue #1232. A new test, not a recount. T1622's 40 x 13 tables gave 346 to 382 distinct words, too few
twin pairs to measure the line drift, and its control failed. This repeats T1622 with a larger table. No
decoding: positions of words in generated text are measured.

Written and pushed before the pilot, before any table of the new size is drawn and before any drift is
computed. "Choice" marks a step the issue leaves open. Rugg's paper (*Cryptologia* 28(1), 2004) was not
read or fetched. **Every layout choice is T1622's or this task's, not Rugg's.**

## What has been seen

- T1607: GC2a and Currier B D values (B: +.064, +.035, +.042, all three pairs passing).
- T1622: its 20 control tables at 40 x 13 (distinct words, twin counts, D). Currier B has 4,205 word
  types on 23,881 tokens and 11 ch/sh twin pairs.
- No distinct word count, D or twin count at any other table size.

## Inputs and code

As [results/t1622/plan.md](../t1622/plan.md), which lists their SHA-256. `scripts/t1629.py` also checks
`scripts/t1622.py` (`e75978ea3a88cab85b113c0f6c15467ef3125bbe6df3ad7c2ccefc67afc8b7d6`).

The wrapper imports `scripts/t1622.py` and edits no file. It sets two module globals at run time, `ROWS`
(from the pilot) and `SEED` (1629). The loader, the three-part split, the part pools, the cell draw, the
grille, the reset and flow variants, the plant, the shuffle, T1607's measure, the gate and the verdict
function are T1622's. It also retitles the Markdown outputs.

## Table-size pilot

- Choice: **columns stay at 13; only rows grow.** A reset line reads columns from the left edge, so
  columns past the line length are never read and add no words. A wider table would also put the plant's
  right half past where most lines end. The issue says rows and columns; this is the part it leaves open.
- Choice: sizes are 40, 80, 120, ... up to 2,400 rows, tried in that order. Currier B has 2,397 lines, so
  rows past 2,400 are never read under reset.
- At each size, 20 tables from `random.Random("1629:pilot:<rows>:<k>")`, k = 0 to 19, and their reset
  texts. Choice: the deciding variant sizes the table. Only distinct word counts are computed.
- Target: the distinct words in the same Currier B lines, 4,205 types on 23,881 tokens. All kept words
  count, including those that do not split.
- **Chosen:** the first size whose median count is at least 90% of the target. The median of 20 is the
  mean of the two middle values.
- Choice: if that median is above 110% of the target, or no size reaches 90%, the sizing cannot be done as
  stated. The verdict is then `undecided` and nothing else is run.
- Flow counts at the chosen size are reported. They do not change the size.

The pilot and the chosen size are committed before any drift is computed.

## Controls, scored first

20 tables of the chosen size from `random.Random("1629:control:k")`, measured as in T1622.

- **Positive.** Planted tables (each row's `ch` cells moved to columns 7-13), read with reset. Bar: ch/sh
  passes in at least 18 of 20. A pass needs 5 or more twin pairs, so fewer than 18 tables with 5 twin
  pairs misses the bar.
- **Negative** (T1622's). The same 20 texts with mid-line words shuffled within each line,
  `random.Random("1629:negative:k")`. Bar: ch/sh passes in at most 1.
- A miss on either bar is `control-failed`, and the 200-table runs are not made.

The controls test ch/sh only. They say nothing about the power for o/qo and t/k. A plant much larger than
the Voynich's drift would not show that a drift of the Voynich's size is seen; the planted D is reported
beside Currier B's +0.064.

## Decision rule

200 tables of the chosen size, `random.Random("1629:table:k")`, the same 200 for both variants. A table
reproduces the drift if all three pairs pass T1607's rule. On the reset tables, in this order:

1. A control misses its bar: `control-failed`.
2. 20 or more tables (10%) reproduce all three: `supported`.
3. Abstain (T1622's): fewer than 100 tables have 5 or more twin pairs for all three glyphs: `undecided`.
4. 0 or 1 tables (under 1%) reproduce: `refuted`.
5. Otherwise, 2 to 19 tables: `mixed`.

## Reported, not deciding

Both variants: per pair the number passing, the number with D above 0, the number with D at or above GC2a
B's D, and the D quantiles (min, 5, 25, 50, 75, 95%, max). Also the number of tables whose three D are all
above 0, whatever their size.

## Commands

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1629.py check
python3.14 -B -s scripts/t1629.py pilot <dl>
python3.14 -B -s scripts/t1629.py time <dl>
python3.14 -B -s scripts/t1629.py control <dl>
bash scripts/t1629_measure.sh <dl>
python3.14 -B -s scripts/t1629.py score <dl>
bash scripts/t1629_repeat.sh <dl> <scratch>
```

`time` prints only the seconds one table takes. The control is committed before any 200-table run.
`t1629_repeat.sh` makes every output again under a different `PYTHONHASHSEED` and compares them byte for
byte.
