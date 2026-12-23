# T1644: recount of T1633

**Verdict: supported.** All 80 deciding rows match on my own code, and the control gate passes. Rerun under
the code's unstated conventions, both of T1633's tables come out byte for byte.

## Deciding values

"Own" is the recount written from the documents. "Code's conventions" is the second pass, written after
reading the code.

| Row | T1633 | Own | Code's conventions | Met |
|---|---:|---:|---:|---|
| GC2a lines / mid-line tokens | 3840 / 27284 | 3840 / 27284 | same | yes |
| IT2a lines / mid-line tokens | 3833 / 25726 | 3833 / 25726 | same | yes |
| Eligible classes, GC2a / IT2a | 12 / 9 | 12 / 9, twin lists equal | same | yes |
| D of the 12 GC2a classes | see below | all equal to 4 places | equal | yes |
| z of the 12 GC2a classes | see below | largest gap .047, within tolerance | equal | yes |
| GC2a Q | 96.99 | 96.02 | 96.99 | yes |
| GC2a p | .0001 | .0001 | .0001 | yes |
| Q, classes with `ch sh k ckh cth` | 46.86 | 46.78 | 46.86 | yes |
| Q, classes without them | 50.13 | 49.24 | 50.13 | yes |
| IT2a Q (p .0001) | 78.60 | 79.31 | 78.60 | yes |
| Planted copies passing, of 20 | 19 | 20 | 19 | yes |
| Unplanted copies passing, of 20 | 0 | 0 | 0 | yes |
| Call | supported | supported | supported | yes |

Every row of the comparison, with its tolerance and source line, is in [checks.csv](checks.csv). No row
fails. The second pass is [conv_control.md](conv_control.md) and [conv_score.md](conv_score.md).

## Per class, GC2a

The last column divides D by the exact permutation SD instead of the SD of 10,000 draws. The squares of that
column sum to 96.99.

| Class | D | z, T1633 | z, own | z, exact SD |
|---|---:|---:|---:|---:|
| `a/o` | +.0400 | +4.29 | +4.25 | +4.30 |
| `ch/d` | -.0783 | -5.04 | -5.02 | -5.02 |
| `ch/k` | -.0257 | -1.39 | -1.41 | -1.40 |
| `ckh/d` | -.0359 | -1.69 | -1.70 | -1.70 |
| `cth/d` | -.0047 | -0.25 | -0.25 | -0.25 |
| `d/e` | +.0548 | +5.49 | +5.44 | +5.49 |
| `d/k` | +.0279 | +1.89 | +1.90 | +1.92 |
| `e/o` | +.0212 | +1.10 | +1.11 | +1.10 |
| `k/sh` | +.0742 | +3.61 | +3.61 | +3.61 |
| `l/o` | -.0057 | -0.31 | -0.31 | -0.31 |
| `l/r` | -.0033 | -0.46 | -0.46 | -0.46 |
| `o/y` | -.0009 | -0.07 | -0.07 | -0.07 |

## Unstated steps

| Step | Documents say | Code does | Own pass did | Effect |
|---|---|---|---|---|
| Null shuffle | shuffle mid-line words | permutes the places over fixed words | permuted the words | other draws; Q 96.02 against 96.99 |
| Null SD | SD over the shuffles | population SD | population SD | none |
| Ties in p | at or above | at or above Q - 1e-12 | at or above Q | none |
| 95th and 99th percentile | not stated | sorted values 9501 and 9901 | values 9500 and 9900 | not deciding |
| Seeds | strings starting `1633:` | `1633:ARM:k`; signs from `1633:sign:ARM:k` | `1633:cal:k` and others; signs from the copy's stream | other draws |
| Plant draws | T1600's plant, class after class | one stream per copy: shuffles a line, then draws a pair as each family word is met | drew all pairs before planting | other draws; 20 planted copies pass against 19 |
| Mirrored plant | the same plant mirrored | reverses the line, plants, reverses it back | moved words left | other draws |
| Arm at T1619's p | 20 copies at T1619's p | reuses the planted arm's seeds and signs | own seeds | not deciding |
| Achieved size of 0 or less | not stated | sets p to 1 | no rule needed | no final move p is 1 |

The plan does say to start the joint move probabilities from T1619's. My first pass recomputed them by
bisection instead of reading T1619's `control.json`. The second pass reads them.

The loader needs no older version. The committed one gives T1619's lists, and the paragraph lines of GC2a and
IT2a hold no braces.

## What the report says that I would word differently

- "The other eight have |z| under 1.9." True of its draws (`d/k` 1.89). With the exact null SD, `d/k` is at
  1.92. Nothing is decided on this.

## Not checked

- `plant.md`, `q_null.svg`, and the report's account of the one missed planted copy.
- `control.json` and `score.json` beyond the digits the two tables print.

## Exposure

This recount was not blind to T1633's values. I read, before counting:

- T1633's `README.md`, `plan.md`, `control.md` and `score.md`, and the T1619 and T1607 documents the issue lists.
- Outside that list: T1600's `plan.md`, which T1607's plan defers to, and `results/t442/t442b_tables.json`.
- T1600's and T1607's plans once before, in T1623. A `tasks.csv` search also printed the start of the T1600 to
  T1602 rows.

I wrote T1623 and T1638. They use their own twins and loader, and neither touches T1619's classes. No `t1633`,
`t1619`, `t1607`, `t1600` or `t442` script was opened before the counts were committed at 3f1fec53.

## Inputs

The SHA-256 of `GC2a-n.txt`, `IT2a-n.txt` and the committed `t442b_tables.json` match T1633's plan.

## Commands

Python 3.10 standard library, Windows, 4 cores, one process at below-normal priority. `<dl>` is the download
folder and `<scratch>` a scratch folder.

| Command | Exit |
|---|---:|
| `sh scripts/t1644_repeat.sh <dl> <scratch>`: seed 0 | 1 |
| the same: seed 1 | 0 |
| the same: `cmp` of the two | 2 |
| `PYTHONHASHSEED=0 py -3.10 -B -s scripts/t1644_recount.py <dl> <scratch>/again0`, after the fix | 0 |
| `cmp` of its counts with seed 1's | 0 |
| `py -3.10 -B -s scripts/t1644_compare.py results/t1644/counts.json results/t1644/checks.csv` | 0 |
| `sh scripts/t1644_conv.sh <dl> <scratch>`, seeds 0 and 1 | 0, 0 |
| `cmp` of the two second-pass outputs | 0, 0 |
| `diff` of them against T1633's `control.md` and `score.md` | 0, 0 |

The first seed 0 run finished its counts, then failed to write them: its output folder was gone by then. The
script now creates the folder again just before writing (ff628ce2). The counting code did not change. A run of
the first pass takes about 15 minutes and of the second about 13.
