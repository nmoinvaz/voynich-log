# T1471: independent recount of T419c

**Verdict: supported.** Under the reviewed code's conventions all 154 rows of `checks.csv` pass.
Sheet, pair and page counts, statistics, r and hand means match to the last printed digit. Every
draw-based value is within tolerance. All twelve control outcomes and all six calls follow.

The plan's own reading did **not** reproduce T419c. Several steps the report leaves out change
counts, and some change calls.

## The main numbers

| Value | T419c | Recount, code's reading | Recount, planned reading |
|---|---:|---:|---:|
| Sheets A / B | 19 / 15 | 19 / 15 | 26 / 20 |
| B S2 pages, ZL | 72 | 72 | 79 |
| B S2 r, ZL | +0.215 | +0.215 | +0.184 |
| B S2 r, IT2a | +0.201 | +0.201 | +0.202 |
| B S2 z, ZL | +3.07 | +3.07 | +2.94 |
| B S2 z, IT2a | +2.96 | +2.97 | +3.04 |

## Limits of the reproduced calls

- **B S2** is `undecided` because IT2a's z is just under the bar of 3. Its permutation standard error
  is about 0.03, so another seed could read `tied`.
- **B S1 e** is `control-failed` on detection shares of 0.76 (ZL) and 0.74 (IT2a) against a bar of
  0.80. T419c logged 0.55 and 0.60 from 20 draws.
- **B S1** depends on the sheet set and on the 1-4 clip on planted lengths. See the table below.

## Unstated steps

Each row switches one step from the code's choice back to the plan's, leaving the rest as the code
has them. The same rows are in `unstated.csv`.

| Step | What the code does | Effect of the planned choice |
|---|---|---|
| loci | paragraph loci only | 11 of 12 statistics change, z by up to +0.17 |
| words | drops any word with a non a-z character | 2 unit counts, 5 statistics change |
| panels | merges foldout panels per folio side, drops fRos | all 12 unit counts change; B S2 reads `tied` |
| runs | only words with exactly one run of the glyph | z by up to +0.42, one gate flips |
| cap | run length capped at 4 | none |
| sheets | complete four-page sheets (`$F`), 30+ words a page, central sheet out | 26 / 20 sheets; four gates flip; B S1 e and i read `undecided` |
| s2pool | permutes i over all qualifying i pages | z by up to -0.18 |
| floor | planted length kept within 1-4 | two gates flip; B S1 e reads `undecided` |
| plant | plants only listed sheets or qualifying pages | two gates flip; B S1 e reads `undecided` |
| ctl_perms | 500 permutations in controls, 20 draws | none |
| neg_bar | negative control needs 0.90 | none |
| not_tied | `not tied` is z < 1 | none |
| hand_min | lists a hand with 3+ pages | eight hand lists change |

The panels effect on S1 comes partly from how the switch is built: a sheet pair that names a foldout
side drops out when panels stay separate. S2 does not use sheets.

Also unstated, with no effect on a reading: the code takes strata headers from ZL for both
transcriptions, and the two files' headers agree on every page IT2a has.

The loaders T419c imports each have one commit, so the committed loader is the logged one. It keeps
the letters inside `{...}`.

## Differences from the reviewed code that remain

- 100 control draws per arm instead of 20.
- Own seeds, one per draw, instead of one stream seeded 4193.
- Plant signs are drawn in sorted page order.

## Slips in T419c's files

1. `results/t419c/t419c.md:3` prints a Python object: `Sheets: 34 (Counter({'A': 19, 'B': 15}))`.
2. `scripts/t419c_stroke_sessions.py:132` draws the S2 plant signs while iterating a set of
   `(folio, side)` tuples. That order changes with Python's hash seed, so the S2 positive draws do
   not repeat between runs. The effect is draw noise only.

## Independence

The plan and the planned-reading counts were pushed before any T419 script was opened (`de14ff3b`,
`1e31715f`). No T419 log was read. I had no memory of T419's code.

In earlier tasks the runner read `t156_161.py`, `zl_lines`, `vx.py`, `t170_176.py`, `t162_169.py`,
`t130_133.py`, `t184_192.py`, `t193_200.py`, `t082_herbal_ab.py`, `t083_ab_bimodal.py`,
`t201_205.py`, `t086_087_line_shape.py`, `t252_joins.py`, `scorecard.py`, `mx.py` and `fold.py`.
None is T419c's script, but T419c imports `mx.py`, `vx.py` and `zl_lines` (`t130_133.py`) directly
or through `t282_sheets.py`.

The issue names surface-laptop-4 and Python 3.10. This ran on the Mac mini with python3.14, as
assigned.

## Commands

All from the repository root, one process. Data: `~/Source/voynich-log/dl/ivtff`, byte-identical to
the `voynich_20261028/data` copies of both files.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1471_recount.py results/t1471/counts.json` | 0 |
| the same into a scratch file, then `cmp` | 0, 0 |
| `nice -n 10 python3.14 -I -B scripts/t1471_reviewed.py results/t1471` | 0 |
| the same into `<scratch>`, then `cmp` of json, both csv and the logs | 0, 0 |

Before the first counts, `t1471_recount.py` stopped twice on its own parse errors (a page without a
folio number, a page without `$H`). Both were fixed before any result was read.
