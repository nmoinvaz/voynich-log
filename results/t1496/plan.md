# T1496 plan: independent recount of T864 (#1099)

Written and pushed before any count. Frozen once pushed.

## Inputs read before this plan

- `results/t864/README.md`, `results/t864/pilot_output.txt`
- `tasks.csv` rows T848, T864; `findings.csv` row F955
- the docstring of `scripts/t848_brevity.py` (it does not say how the 76 Bible stretches are cut)
- seen by accident in the same ledger grep: row T855 and row F949, which names T848's parser lines
  (drawing gap deleted, fRos dropped); issue titles from three searches; no closing comment
- my own memory notes on earlier recounts (T790 V0 parse)

No `t864` or `t848` script body, import, or `curves.csv` / `summary.csv` has been opened.

## Order of work

1. Push this plan.
2. Blind Voynich counts (4 cells, with and without space) under the conventions below; push.
3. Open `curves.csv`, the reviewed scripts and their imports; adopt their conventions for the steps
   the reports leave unstated; cut and count the 76 Bible stretches in my own code.
4. Compare, toggle each unstated convention, run twice, write up.

The Bible cut is unstated in the sources allowed for step 2, so no Bible count is made before step 3.

## Blind conventions (Voynich)

- Files `ZL3b-n.txt`, `IT2a-n.txt`. Pages with `$L` A or B, all page names. P loci only.
- Every `<...>` tag is removed and its neighbors joined (F955: the loader joins at drawing markers).
- `[a:b]` takes `a`; `{x}` keeps `x`; split on `.`, `,` and whitespace; keep words that are all `a-z`.
- Glyphs: `ch`, `sh` one symbol; every other letter one symbol.
- One stream per cell in file order, each word followed by a space. Contexts cross words, lines, pages.
  Without space: the same stream with the spaces left out.

## Estimator

- V = distinct symbols in the stream. P[-1] = 1/V.
- P[n](x) = (c(ctx, x) - 1 + k P[n-1](x)) / (c(ctx) - 1 + k), k = 1, ctx = the n preceding symbols.
- h_n = -mean log2 P[n], n = 0..6. Unstated start rule, blind choice: every position is scored, and a
  position with fewer than n predecessors uses the shorter context it has.

## Tolerances (fixed before any count)

| value | source | match when |
|---|---|---|
| Voynich A h0..h6 per reading | pilot_output.txt | equal after rounding to 3 decimals |
| group median h0..h6 | README per-text table | equal at 3 decimals |
| group h2 - h3 min/median/max, with and without space | README | equal at 3 decimals |
| minimizing order and its counts | README, pilot_output.txt | exact |
| Bible per-language medians | pilot_output.txt | equal at 2 decimals |
| Bible A median, median of successive differences, five smallest h2 - h3 | pilot_output.txt | 3 decimals |
| F955 cell values -.105, -.103, -.039, -.037; Bible range +.35 to +.58 | findings.csv | at the printed digits |
| per-text values | curves.csv (opened in step 3) | equal at its printed digits |

Timm and Naibbe rows are taken as printed and not recomputed.

## Verdict

- supported: every Voynich and Bible value matches and the reading follows (all 4 Voynich cells bottom
  at order 2 with and without the space; all 76 Bible stretches at order 3 or 4).
- refuted: one value fails, shown with a concrete case.
- undecided: a check cannot run.
- If the values reproduce only under the loader as it ran when T864 was logged, judge under it and
  report the committed loader's values beside.

## Run

Python 3.10.0 standard library, one process, below-normal priority, `-I`. Two runs byte-identical.
Solver at 73d38a1c (not used).
