# T1549: recount of T071 (edge MI excess over within-word MI)

**Verdict: supported, under the loader as it ran when T071 was logged** (letters inside `{...}` deleted).
Every deciding value, the four gates and the call reproduce under the reviewed code's conventions.
Under the loader committed in `scripts/vx.py` today (braces kept) 5 rows fail by 0.001 to 0.004 and the
gates and the call do not change. The R values that decide the verdict are not marginal.

## What was tested

Whether R = (edge MI excess across a space) / (within-word adjacent-glyph MI) follows from T071's stated
rule when recomputed by someone who did not write T071, T070 or T045. Python standard library only.
The reviewed scripts were read only after `stage1_*` counts were saved (`stage1_sha256.txt`).
Printed before counting: the two-line docstrings of `t071_stream_cut.py` and `t045_separators.py` and the
`vx.py` docstring (first 5 lines).

Two stages:

1. Stage 1 (`scripts/t1549_count.py`): my reading of the reports alone. It does not reproduce the logged
   numbers (the reports leave 12 steps unstated, table below). Edge excess for A is 0.118, but A edge MI
   is 0.156 against 0.144, A within-word MI 1.417 against 1.401 and the language baselines are 2 times too small.
2. Stage 2 (`scripts/t1549_recount.py`, `scripts/t1549_check.py`): the same rule under the reviewed code's
   conventions, reimplemented without importing it.

## Results (stage 2, logged loader for Voynich)

Printed target in brackets. Exact rows match to the printed digit. Draw rows are inside 4 SE plus half
a digit (SE of the target from 5 draws, own mean of 500 draws). Same-seed rows (seeds 0 to 4) also match
the printed digits for every row.

| Text | Words | Edge MI | Edge excess | Within-word MI | R |
|---|---:|---:|---:|---:|---:|
| Voynich A | 11,232 | 0.1435 [0.144] | +0.1170 / +0.1180 same seeds [+0.118] | 1.4007 [1.401] | 0.084 [0.08] |
| Voynich B | 23,039 | 0.2383 [0.238] | +0.2260 / +0.2259 [+0.226] | 1.6307 [1.631] | 0.139 [0.14] |
| Timm | 10,832 | 0.0314 [0.031] | +0.0179 / +0.0186 [+0.019] | 1.5127 [1.513] | 0.012 [0.01] |
| Latin | 30,000 | 0.0386 [0.039] | +0.0300 / +0.0299 [+0.030] | 0.7033 [0.703] | 0.043 [0.04] |
| Italian | 30,000 | 0.0905 [0.091] | +0.0772 / +0.0775 [+0.078] | 0.8471 [0.847] | 0.091 [0.09] |
| German | 30,000 | 0.0857 [0.086] | +0.0742 / +0.0742 [+0.074] | 1.0392 [1.039] | 0.071 [0.07] |
| Finnish | 30,000 | 0.0392 [0.039] | +0.0292 / +0.0291 [+0.029] | 0.6942 [0.694] | 0.042 [0.04] |
| Vietnamese | 30,000 | 0.1924 [0.192] | +0.1470 / +0.1470 [+0.147] | 2.3209 [2.321] | 0.063 [0.06] |
| Latin re-cut (seed 1) | 29,976 | 0.4989 | +0.4876 [+0.488] | 0.4954 [0.495] | 0.984 [0.98] |

Voynich counts (paragraph lines `P*`, pages with `$L=A` or `$L=B`): A 114 pages, 1,557 lines, 11,232 words,
46,213 glyphs; B 82 pages, 2,467 lines, 23,039 words, 106,043 glyphs. The reports print no counts, so
these have no target.

Control over 30 re-cuts (seeds 0 to 29): mean excess +0.4924, mean R 0.9959, SD of one draw 0.0053 (excess),
0.0131 (R). The logged draw is seed 1.

Gates (R of the control from seed 1 = 0.9843, so stream-cut threshold 0.8 x 0.9843 = 0.787, printed 0.79;
largest language R = Italian 0.091, printed 0.09):

| Text | R | stream-cut (>= 0.787) | word-like (<= 0.091) | Logged | Margin |
|---|---:|---|---|---|---|
| Voynich A | 0.0835 | False | True | False, True | clear (0.0076 below Italian, 4 SE = 0.003) |
| Voynich B | 0.1386 | False | False | False, False | clear |

Call: B is above every language (0.139 against a maximum of 0.091, a factor of 1.5 over Italian); A is
inside the language range. A is above four of the five languages (Latin 0.043, Finnish 0.042, Vietnamese
0.063, German 0.071) and below only Italian. "Word-like" for A means "not above the maximum", not "typical".

## Committed loader (braces kept)

`scripts/vx.py:37` keeps the letters inside `{...}`. Run today, `t071_stream_cut.py` prints A +0.119 / 1.405
and B +0.225 / 1.635 (`reviewed_run_t071.txt`); `t045_separators.py` prints A 0.147 / +0.119 and B +0.225
(`reviewed_run_t045.txt`). My recount of the same loader gives the same digits. Failing cases:

| Row | Logged | Committed loader | Where |
|---|---|---|---|
| A edge MI | 0.144 | 0.147 | results/t045.md:3 |
| A edge excess | +0.118 | +0.119 | results/t071.md:3 |
| A within-word MI | 1.401 | 1.405 | results/t071.md:3 |
| B edge excess | +0.226 | +0.225 | results/t071.md:4 |
| B within-word MI | 1.631 | 1.635 | results/t071.md:4 |

R, the gates and the call are unchanged (A 0.084, B 0.138). T071 and T045 therefore cannot be regenerated
with the committed `vx.py`. The `{...}` change is the only difference I found that reproduces the logged digits
(the 6 Voynich cells edge MI, excess and within-word MI for A and B match to the digit); I did not see the earlier loader itself.
The T045 hapax share (not deciding) also moves: A 20.6% against 19.9%, B 16.4% against 16.1%.

## Unstated steps (plan defects, not failing checks)

Stage 1 column: what I did from the reports. Code column: what the reviewed code does, used in stage 2.

| Step | Stage 1 | Reviewed code | Effect when stage 1 differs |
|---|---|---|---|
| Bible length | first 60,000 words | first 30,000 (`t071_stream_cut.py:23`, `t045_separators.py:30`) | shuffle baseline half the target's (Latin 0.0045 against 0.009); excess +0.027 against +0.030 |
| Pseudo-page size | 150 words | 300 (`vx.py:65`) | small |
| Bible word split | whitespace, then keep letters | split at every non-letter, non-mark character (`slot_types.py:36`) | apostrophes split words |
| Shuffle draws | 500 | 5, seeds 0 to 4 (`t045_separators.py:15`) | SE of the target's baseline is SD/sqrt(5) |
| Re-cut rule | random permutation of word lengths, 30 draws | draw lengths with replacement, one draw, seed 1 (`t071_stream_cut.py:16`) | none that matters (R 0.995 against 0.984) |
| Glyph units for Timm | single letters | cth ckh cph cfh ch sh (`vx.py:74`) | within-word MI 1.776 against 1.513 |
| Words kept in ZL | drop words with `?` only, keep `@NNN;` as a glyph | keep words matching `[a-z]+` only (`vx.py:38`) | A 11,300 against 11,232 words |
| `{...}` | kept | kept in the committed loader, deleted when logged | see above |
| `<~>` | split | removed without a split (`vx.py:36-37`) | rare |
| Apostrophe | removed | word dropped | rare |
| Comma | splits | splits (`vx.py:37`) | none |
| Line ends | crossing counted | crossing counted (page word lists, `vx.py:48`) | none |
| Within-word MI "on the same pair cells" | tried 3 readings | all adjacent glyph pairs inside words, own table (`t071_stream_cut.py:9`) | restricting to the edge cells gives 0.85 (A, stage 1), not 1.401 |

The phrase "on the same pair cells" in T071's rule does not describe the code. The within-word MI is
the plain adjacent-glyph MI over all words. The restricted readings (stage 1, A: W2 1.370, W3 0.847) do not reproduce.
Stage 1 gate outcomes still hold under my own conventions (A word-like, B above all five languages).

## Checks

`checks.csv`: 80 rows, 75 pass, 5 fail (all the committed-loader rows above; `where` holds the file:line).
Rows by class: exact (edge MI, within-word MI, same-seed excess and R), draw (excess, R, control),
gate, call. `plan.md` holds the tolerances, written before any count.

Hash order: `stage2_*.csv` and `checks.csv` are byte-identical over PYTHONHASHSEED 0 to 4 and
against the first run (`stage2/hashseed_sha256.txt`). A second stage 1 run (hash seed 3) of A, Timm, Latin and the control is byte-identical to the saved files. No value depends on set or dict order.

## Limits

- The loader as logged is inferred from which variant reproduces the digits, not read from history.
- T071 rests on 5 shuffle draws and one re-cut. Draw SDs are small (0.001 to 0.002 on excess), so this does
  not change a gate.
- Not recounted (not deciding): hapax share, T070's cipher table, the T045 separator call.
- The Vietnamese text is `Vietnamese.xml` (syllables), not the tokenized file.

## Files

```
scripts/t1549_count.py       stage 1
scripts/t1549_recount.py     stage 2
scripts/t1549_check.py       checks.csv
scripts/t1549_summary.py     stage 1 summary
results/t1549/plan.md  README.md  checks.csv
results/t1549/stage1/  stage1_summary.csv  stage1_sha256.txt
results/t1549/stage2/  hashseed_sha256.txt
results/t1549/reviewed_run_t071.txt  reviewed_run_t045.txt
```
