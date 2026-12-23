# T1277: recount of T829

**Supported.** All 28 deciding rows match, under the reviewed code's convention. One row that does not
decide fails.

T829's plan cites "T806's D" without restating it. My first pass, written from T829's plan and report
alone, did not reproduce the numbers. The numbers match once T806's steps are taken over.

## Main numbers

| Value | T829 | Recount | First pass |
|---|---:|---:|---:|
| B free D, ZL / IT2a | .097 / .093 | .097 / .093 | .079 / .078 |
| B held D, ZL / IT2a | .043 / .043 | .042 / .043 | .037 / .043 |
| held over free, ZL / IT2a | .44 / .46 | .44 / .46 | .47 / .55 |
| placebo p, ZL / IT2a | .32 / .39 | .29 / .43 | .29 / .41 |
| certain spaces only, ZL | +.034 | +.034 | +.033 |
| A free D, ZL | +.066 | +.065 | +.055 |
| two last glyphs held, ZL / IT2a | .019 / .024 | .018 / .024 | .018 / .026 |
| spread plant, two glyphs, ZL / IT2a | .046 / .051 | .045 / .050 | .046 / .052 |
| gate, spread tie supported | 200 / 200 | 200 / 200 | 200 / 200 |
| gate, junction and four other arms supported | 0 | 0 | 0 |

## The row that fails

`results/t829/README.md:18`, A in IT2a with the last glyph held: p .020 in T829, .007 here, tolerance
.0084. D matches (.032 and .031). A run of 19,999 draws gives p .014 (`pcheck.json`), which lies between
the two 999-draw values. I read this as draw spread. No B value and no F923 number is involved.

## Unstated steps

Full detail with file and line is in `unstated.csv`. All were taken from the reviewed code.

| Step | Reviewed code |
|---|---|
| words counted | only the 3rd to the second-last on a line, none beside a drawing gap |
| drawing gap | no pair crosses it |
| residual | page mean, then mean at the same place in the line, redone each draw |
| E_k | mean residual product less its draw mean, over the observed mean square |
| D >= E1/2 | E1 of the same test |
| plants | T806's latent mix and F771 slopes; junction chain restarts after an uncounted word |

The first three steps together explain the first-pass gap: with them off, free D is .080 (ZL) and .081
(IT2a). T806's plan states most of these. It was outside my reading list before the counts.

## Text notes on T829's files

1. **The junction's share is stated two ways.** `findings.csv:924` says the junction "carries a bit more
   than half". `results/t829/README.md:52` says the last glyph accounts for about 40%. The first is
   1 - .44. The second also allows for what the hold costs a tie spread through the word (.073 of .096
   in ZL). The finding and the report should not differ here.
2. **The word set is not said.** `results/t829/README.md:3` and `findings.csv:924` speak of touching
   words. Only interior words are counted: 15,363 of 23,128 readable B words in ZL. The "86% of words
   can move" at `results/t829/README.md:38` is a share of those.

## Limits

- The final counts were written after reading T829's and T806's code. They are my own code in pure
  Python, with my own draws, but the parse steps are theirs.
- A gate run here uses 19 draws, then 99 where D is above .02. T829 used 999.
- The README's "D equals F901's exactly" code check was not rerun. It needs T806's numpy draws.
- T829's scripts were not run.

## Independence

`plan.md` was pushed before any count (24e36764), and the first-pass counts before any T829 code was
opened (04dc8576). This session held no memory of T829's code. Its memory index has one line naming
T829 and its verdict.

The run was on a Mac mini with python3.14, not the runner and Python 3.10 named in issue #880.

## Commands

All with `nice -n 10 python3.14 -I -B`, one process at a time. `R` is `results/t1277`.

| Command | Exit |
|---|---:|
| `scripts/t1277_recount.py score R` | 0 |
| `scripts/t1277_recount.py gate R` | 0 |
| `scripts/t1277_convention.py score R` | 0 |
| `scripts/t1277_convention.py gate R` | 0 |
| `scripts/t1277_convention.py effects R` | 0 |
| `scripts/t1277_convention.py pcheck R` | 0 |
| `scripts/t1277_checks.py R` | 0 |

Second runs went to a scratch folder. `score`, `gate`, `effects`, `pcheck` and the first-pass score are
byte-identical (`cmp`). The first-pass gate ran once.

One slip of mine: the first chain of second runs wrote the first-pass score over the second convention
score. The convention score was rerun into its own folder and matches. The first-pass script now writes
`first_score.json` and `first_gate.json`.
