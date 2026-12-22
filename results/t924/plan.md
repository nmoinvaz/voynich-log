# T924 plan: independent recount of T879's V3 arm (lags 2 to 5)

Written before any token, pair or statistic was computed. Script: `scripts/t924_recount.py`. Review only: the reviewed scripts (`scripts/t879*.py`, `scripts/t865*.py`) are not imported or run, and not read until the recount and comparison are filed.

## What I read first

`results/t879/plan.md`, `results/t879/README.md`, and the task rows for T865 and T879 in `tasks.csv`. I had also looked at the column names and rows of `results/t879/reader.csv` and `results/t879/scores.csv` and a listing of the data file, so the comparison targets are known. The parse below is written from the plan's words, not tuned to the targets; no count has been run.

## Claim under review

T879 arm L (V3): pooled in-line pairs at lags 2, 3, 4, 5; d25 = (sum of z_i z_(i+lag) minus the exact within-page expectation) / (pairs x s2); p_pos from 10,000 within-page shuffles. Filed: pooled d +.0359 (ZL3b-A), +.0335 (ZL3b-B), +.0346 (IT2a-A), +.0315 (IT2a-B); pairs 23,693, 57,884, 23,244, 57,086; bar +.02 with p_pos <= .0025; V3 supported if all four reach.

## Reading, as I rebuild it (primary)

- Files `dl/ivtff/ZL3b-n.txt` and `dl/ivtff/IT2a-n.txt`. Page = header `<fNNN>`; cell by the header's `$L=A` or `$L=B`. Cells ZL3b-A, ZL3b-B, IT2a-A, IT2a-B.
- Lines: loci whose type starts with `P` (`@P0`, `+P0`, `=Pt`, `*P0`, ...). A line is one slot group; pairs never cross lines.
- Text: inline `<...>` comments removed, except `<->` and `<~>`, which become spaces. Words split on `.`, `,` and spaces.
- A token is kept only if it matches `[a-z]+` in full. Any token with other characters (`[a:b]` alternatives, `{..}` ligatures, `@NNN;`, `'`, `?`, `!`) is dropped, and its neighbors become adjacent in the line (the plan does not say what happens to the neighbors).
- Glyph units (`cth ckh cph cfh ch sh`) do not enter V3: the statistic uses type counts only.
- fRos: the plan reads "ZL3b-n by page language A or B". Literal reading: `<fRos>` has `$L=B` and is included. Primary here is the literal reading; the run also prints the reading with fRos left out. The call is judged under the reviewed code's convention once I read it.
- Type = the string. z = mid-rank (ties averaged) of each token's type count, ranking over the cell's tokens, minus the mean rank. s2 = population variance of z over the cell's tokens.
- Pairs: for lag L in 2..5, token positions (i, i+L) in the same line. Pooled = sum over the four lags.
- Expectation: within a page of n tokens with sum S and sum of squares Q, E[z_a z_b] over two different slots = (S^2 - Q) / (n (n - 1)); times the page's pair count, summed over pages.
- d25 = (observed sum - expected sum) / (pairs x s2).
- Null: 10,000 uniform shuffles of tokens within each page, line slots fixed; p_pos = (1 + count(null d >= observed)) / 10,001, p_neg likewise. Seed `Random(f"924:{cell}")`, 4 cells in 4 processes.
- Upper bound (extra): page bootstrap, 10,000 draws, 97.5% quantile of d25 recomputed on resampled pages with the cell's z and s2 fixed.

## Checks

| id | check | decisive |
|---|---|---|
| C1 | per cell and lag, pair count against `results/t879/reader.csv` (exact), and the pooled sum against `scores.csv` | yes |
| C2 | pooled d25 to 4 decimals against `scores.csv` | yes |
| C3 | p_pos: my value and the filed value (.0001 at the floor) both <= .0025, and mine within 3 binomial standard errors of the filed value | yes |
| C4 | cell call (reaches if d25 >= +.02 and p_pos <= .0025) and V3 supported | yes |
| C5 | tokens, types, pages, lines against `reader.csv` | no (parse check) |
| C6 | null sd against `nullsd.csv` lags2-5_sd (to 3 significant figures, Monte Carlo) | no |
| C7 | page-bootstrap upper bound against `scores.csv` (Monte Carlo, bootstrap unit unstated) | no |
| C8 | single-lag d against `beside.csv` (README table, 3 decimals) | no |
| C9 | README claims: lags 2 to 5 pool 23,000 to 58,000 pairs; pooled +.031 to +.036; upper bounds +.042 to +.051; lag range +.020 to +.052 | no |

## Decision rule (fixed now)

- supported: every decisive check (C1 to C4) passes in all four cells under the reviewed code's reading of the unstated steps.
- refuted: one decisive check fails under that reading, with a concrete case (cell, lag, file:line).
- undecided: a decisive check cannot run.
- A difference that only a literal-versus-code reading of an unstated step explains is a plan defect and goes in the unstated-steps table, not in the failing checks.
- Anything chosen after seeing the numbers is labeled exploratory.

## Unstated-steps table (filled after reading the code)

Steps listed up front: glyph units, apostrophes, `[a:b]` and `{..}` markup, commas, drawing gaps `<->` `<~>`, fRos, token-level versus type-level mid-rank, non-`P` loci, pages without `$L=A/B`, dropped-token adjacency, s2 definition, shuffle unit, p_pos formula, bootstrap unit.
