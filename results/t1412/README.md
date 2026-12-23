# T1412: recount of T054's Voynich A and B rows

**Verdict: supported**, under the reviewed code's conventions and the loader as it ran when logged
(letters inside braces deleted). All 10 deciding checks pass.

| Value | A: T054 | A: recount | B: T054 | B: recount |
|---|---:|---:|---:|---:|
| Share within 10 words | 23.1 | 23.13 | 23.6 | 23.60 |
| Shuffled, own seed | 20.7 | 20.59 | 20.8 | 20.66 |
| Excess, own seed | +2.4 | +2.54 | +2.8 | +2.94 |
| Shuffled, seeds 0-4 | 20.7 | 20.69 | 20.8 | 20.78 |
| Excess, seeds 0-4 | +2.4 | +2.44 | +2.8 | +2.82 |
| Median distance (not printed by T054) | | 12 | | 19 |

Both calls hold: each excess is at least 2.1 (half of Timm's printed +4.2) and above +0.5.
Own-seed tolerances are 0.51 (A) and 0.64 (B) points.

## Committed loader

`scripts/vx.py` now keeps the letters inside braces. It gives shares of 22.68 (A) and 23.50 (B)
against the logged 23.1 and 23.6, so the committed code no longer reproduces results/t054.md:3-4.
The shuffled values, excesses and calls stay within tolerance.

## Unit of the edit

The issue's rule says one edit "in glyph units". T054's report and task row name no unit, and the
reviewed code edits EVA letters. That convention decides. With ch, sh and the bench gallows as one
glyph the shares are 29.34 (A) and 26.97 (B) and fail; the excesses (+2.80, +3.17) still pass both
calls.

## What ran

Python 3.14 standard library, one process, `nice -n 10`. D is ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt,
identical to the copy the reviewed loader reads.

| Step | Command | Exit |
|---|---|---:|
| Blind pass, at commit f567a22f, output blind.txt | `python3.14 -I -B scripts/t1412_recount.py D 200` | 0 |
| Final run | `python3.14 -I -B scripts/t1412_recount.py D results/t1412` | 0 |
| Second run into <scratch> | `python3.14 -I -B scripts/t1412_recount.py D <scratch>` | 0 |
| Compare | `cmp` on recount.txt and checks.csv | 0 |

The blind pass used glyph units, all loci and a continuous stream. It gave shares of 29.06 and 26.92,
which do not match.

In checks.csv, rows marked deciding "no" are the committed loader, the seeds 0-4 replay, the medians
and one-step variants. The variants were run after the results were seen and are exploratory.
Timm's and the five languages' rows were not recomputed.

Unstated steps and their effects are in unstated.csv.

## Text slips

- tasks.csv:55: the T054 row promises a median. scripts/t054_selfcite.py:16-26 computes none, and
  results/t054.md prints none.
- results/t054.md:1-12: tables and calls only. It does not say paragraph loci, same-page lookback,
  EVA-letter edits or five shuffles.
- results/t054.md:3-4: logged with the loader that deleted braces; scripts/vx.py:37 now keeps them.
- findings.csv:49: "in the previous 10 words" means within the same page, which it does not say.
