# T1222 plan: independent recount of T576 (issue #825)

Written and committed before any count. Python 3.10 standard library, one process at below-normal priority, no subagents.
Solver (`git log -1 --format=%h -- solver` on origin/main cf25f355): 73d38a1c. The task is stdlib-only and never runs the solver.

## What is recounted

Read before counting: `results/t576/plan.md`, `results/t576/t576.md`, `results/t576/TEXTS.md`, finding F655, and the closing
summaries of #192 (T576), #689 (T1086 replay) and #187 (T571). No T576 or T571 script is read, imported or run before the counts
are committed.

| Quantity | Source of the input | Rule |
|---|---|---|
| Opening concentration, 1 - H / ln 19, and q share, per table | `voynich_20261028/controls/references/naibbe_tables.csv` (Greshko's table, the 6 tables x 23 `prefix` + 23 `unigram` spellings), first glyph of each spelling | exact: 6 decimals as printed in `results/t576/plan.md`, q share as a count of 46 |
| Edge excess, per arm and seed (B and A, seeds 860-864; r to alpha, beta1, beta2, beta3, gamma1, gamma2; no y entry) | the 70 committed texts `*.lines.jsonl` at branch `agent/t576-open-concentration` commit 66bb3c7 (main keeps only B seed 860) | exact: 3 decimals as printed per seed and per median in `t576.md` |
| Median over seeds 860-864, per arm | my per-seed values | exact |
| Spearman rho, B and A, against concentration and against q share; tied-gamma sensitivity | my medians and my concentrations, average ranks for ties, unrounded concentration for gamma1 vs gamma2 | exact: 2 decimals as printed (+.14, +.09, +.29, +.23, -.90, -.75) |
| T571 y arms vs concentration (exploratory) | the printed y-arm medians in `t576.md` (T571's texts are not in T576's folder) | arithmetic check only, +.14 B, +.14 A |
| No y entry as share of r2 | my medians | 53.1% B, 56.6% A |
| Verdict rule | my rhos | refuted if rho_c <= .2; favored if rho_c >= .8 and rho_c - rho_q >= .2 |

Not recounted: Voynich B/A edge excess (+.250, +.138; needs a transcription reader, not a table or a generated text), the 12 T448
traits, medians of traits missed, reader recovery. They are listed as out of scope, not as passed.

## Unstated steps decided before counting

- First glyph of a spelling: EVA tokens, with `ch`, `sh`, `cth`, `ckh`, `cph`, `cfh` as one glyph and every other letter alone. The
  distinct count over the six tables must be 19 (the denominator ln 19); if it is not, the split is wrong.
- Entropy is the natural log of the first-glyph distribution over the 46 spellings of a table (23 prefix + 23 unigram, suffix excluded),
  one count per spelling.
- A text is a list of lines of words of glyph tokens, as stored. A word's edge uses its last glyph and the next word's first glyph.
- The permitted documents do not define `gates.py`'s edge excess. I take its definition from `scripts/gates.py` (a shared module, not a T576
  or T571 script) after this plan and the concentration pass are pushed, implement it myself and list it in the unstated-steps table as
  taken from reviewed code, not as independent.
- Each such convention goes to `unstated.csv` with its measured effect where a toggle is cheap.

## Tolerances (written before any count)

- Everything in the table above is exact at the printed decimals. A mismatch of one unit in the last printed digit fails the check.
- If the edge excess uses a sampled null, I replay its seeded stream bit for bit with the standard library's `random` (the Mersenne
  Twister is the same everywhere) and the per-seed values must match exactly. I also report an exact or large-draw null beside it.
  For any draw-based value without a replayable stream the tolerance is 3 Monte Carlo standard errors of my own draws (at least 20
  repeat draws), recorded in the checks file.
- The prose gap "gamma1 and gamma2 differ by 0.000015" is judged against my unrounded gap rounded to 6 decimals. The printed
  concentrations (0.427970, 0.427956) already differ by .000014. A mismatch there is reported as a text discrepancy and decides no rank
  (gamma1 above gamma2 either way); the verdict follows the issue's exact list (edge excess, concentration, rho). The coordinator may overrule.

## Verdict rule (issue #825)

supported if every exact value matches; refuted if one fails under the stated reading, with a concrete file:line case; undecided if a
check cannot run. Failing cases go to `checks.csv` as `file:line`. Two runs are compared byte for byte.

## Files

`scripts/t1222_recount.py`, `scripts/t1222_compare.py`, `results/t1222/{plan.md,checks.csv,unstated.csv,README.md}`.
