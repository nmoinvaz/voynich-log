# T1622 plan: does a grille moved over one table make the line drift?

Issue #1225. A new test, not a recount. Rugg (*Cryptologia* 28(1), 2004) proposed that the text was made
with a Cardan grille slid over a table of word parts. T1607 confirmed that `ch`, `o` and `t` words sit
further right inside a line than their `sh`, `qo` and `k` twins. This asks whether a random table read
line by line gives that drift. No decoding: positions of words in generated text are measured.

Written and pushed before any table is drawn or any text generated. "Choice" marks a step the issue
leaves open. Rugg's paper was not read or fetched. **Every layout choice below is this task's, not
Rugg's.**

## What has been seen

The GC2a and Currier B values of T1607 (B: D = +.064, +.035, +.042, all three pairs passing). No part
pool, table, generated text or generated statistic.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `scripts/t1600.py` | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |
| `scripts/t1607.py` | `b32b4d71cb319054b20b289ed5279a7c9cf6f1b4ff5bb20ead21ae61df0332d2` |
| `scripts/t463_slots.py` | `cf0a05bb4661279e9d626da9b46d12e9844ff69d4a8bb5b090f1111fbf54f26e` |
| `scripts/t442_ivtff.py` | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |

`scripts/t1622.py` stops if any of these differs.

## Text and split

- Lines: T1607's loader on GC2a (paragraph lines with 4 or more kept words), Currier B only. They give the
  part pool, the line count and the words per line.
- Three-part word. Tiltman (1951) split words into beginnings, middles and ends, and Stolfi (2000) into
  layers (T664, F769). Choice: the split uses Zattera's 12 slots as T463 implements them. Beginning is
  slots 1-3 (`q s d`, `o y`, `l r`). Middle is slots 4-7 (gallows, `ch sh`, benched gallows, `e` run).
  End is slots 8-12 (`s d`, `o a`, `i` run, `d l r m n`, `y`), so `qokeedy` is `qo`, `kee`, `dy`.
- Choice: each unit goes to the first slot that takes it, left to right. A word that does not fit in one
  pass, or holds a letter outside the slot alphabet, gives no parts.
- Choice: the pool holds one beginning, one middle and one end per splitting token, so parts are drawn in
  proportion to tokens. Empty parts are kept.

## Table and grille

- Choice: R = 40 rows, C = 13 cells per row, so 39 part columns. These are the sizes remembered from
  secondary accounts of Rugg's table. They are not checked against the paper.
- Choice: each cell's three parts are drawn independently from the three pools. A cell whose three parts
  are all empty is drawn again. There are no blank cells.
- Choice: the window covers one cell, three adjacent part columns in one row. Grilles with holes at
  different heights are not modeled.
- Table `k` uses `random.Random("1622:table:k")`, k = 0 to 199. Choice: both variants read the same 200
  tables.

## Variants

- **reset** (deciding): line `n` of the text (from 0, in file order) reads row `n mod 40` from its left
  edge. Word `i` reads column `i mod 13`. Choice: a line longer than 13 words wraps to the left edge of
  the same row.
- **flow** (reported): the grille moves one cell right per word across the whole text, then to the next
  row, then back to the top. Lines have no effect. It starts at row 0, column 0.

## Measure

T1607's code, unchanged, on each text: `scripts/t1600.py` as `scripts/t1607.py` imports it. Twin lists
come from the generated text's own mid-line types (30 or more tokens each). Null: 1,000 within-line
shuffles, `random.Random(1600)`, 99th percentile. A pair passes with D above it, the length-stratified
difference above 0 and at least 2/3 of twin pairs with D above 0. As in T1607, a pair with fewer than 5
twin pairs cannot pass.

A table reproduces the drift if all three pairs pass. All three tests want D positive, which is the
Voynich's sign.

## Controls, scored first

- **Positive.** 20 tables from `random.Random("1622:control:k")`. Choice for "ch parts in its right
  half": in each row, the cells whose middle part starts with `ch` move to random columns among columns
  7-13 (counting from 1). The other cells fill the rest in random order. A row with more than 7 such cells
  puts the extra ones in the next columns leftward. Read with reset. Bar: ch/sh passes in at least 18.
- **Negative** (added; the issue names no negative control). The same 20 texts with mid-line words
  shuffled within each line, `random.Random("1622:negative:k")`. This cuts the tie between column and
  place. Bar: ch/sh passes in at most 1.
- A miss on either bar is `control-failed`, and the 200-table runs are not made.

The controls test ch/sh only, as the issue's control does. They say nothing about the power for o/qo and
t/k.

## Decision rule

On the 200 reset tables, in this order:

1. A control misses its bar: `control-failed`.
2. 20 or more tables (10%) reproduce all three pairs: `supported`.
3. Abstain (added): fewer than 100 tables have 5 or more twin pairs for all three glyphs: `undecided`,
   because the generated texts are then too poor in twins to judge.
4. 0 or 1 tables (under 1%) reproduce: `refuted`.
5. Otherwise, 2 to 19 tables: `mixed`.

## Reported, not deciding

- Both variants: per pair the number passing, the number with D above 0, the number with D at or above
  GC2a B's D, and the D quantiles (min, 5, 25, 50, 75, 95%, max).
- Both variants: tables whose three D are all above 0, whatever their size.

## Commands

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1622.py check
python3.14 -B -s scripts/t1622.py time <dl>
python3.14 -B -s scripts/t1622.py control <dl>
bash scripts/t1622_measure.sh <dl>
python3.14 -B -s scripts/t1622.py score <dl>
bash scripts/t1622_repeat.sh <dl> <scratch>
```

`time` prints only the seconds one table takes. The control is committed before any 200-table run.
`t1622_measure.sh` runs reset and flow side by side. `t1622_repeat.sh` makes every output again under a
different `PYTHONHASHSEED` and compares them byte for byte.
