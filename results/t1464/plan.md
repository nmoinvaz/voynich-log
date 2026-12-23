# T1464 plan: independent recount of T418c and T418c2

Written before any count. Python standard library only. The scripts under review
(`t418c_short_line_end.py`, `t418c2_line_end_groups.py`) and their imports are not imported or run
until the blind counts are saved (`blind_counts.csv`); they are read only after that.

## Hypothesis
T418c's and T418c2's logged values follow from the stated rules when recomputed by a runner who did
not write T418.

Source rules (reports, T418 task row, F451 only): s = mean glyph-unit length of words 2..n-1 minus
the last word's length. Cells by line kind in ZL3b and IT2a, layouts A and B. Intervals: 95%,
pages resampled. T418c: F = non-final, non-first paragraph lines weighted to the short lines'
word counts; Sh = paragraph-final lines with fill <= .6; R = Sh / F; Latin and plant controls.
T418c2: N non-final, FF full paragraph-final (fill > .6), SF short paragraph-final (fill <= .6);
shuffled-word plants (none, margin, form, continuation).

## Scribe-process question
Does a line that will not be filled end on a shorter word? Favored over the strongest alternative
(a recount that cannot reproduce the cells, i.e. the rule is not what ran) when every deciding value
matches under the stated rules plus the reviewed code's conventions for unstated steps.

## Deciding rows (verdict)
1. T418c Voynich table: line counts (full / short matched / full final), F, Sh, R, intervals, and
   readings, for ZL and IT2a, layouts A and B, with and without last words in m/g.
2. T418c control outcome: Latin plants found 0 of 10 each, control tallies, "Controls: FAIL".
Exploratory rows (checked, do not decide): all of T418c2 (header says exploratory), F451's
+.37/+.53, -.19/-.15, -.48/-.43 values, and T418c2 shuffled-word plant counts of 10.

## Tolerances (fixed now)
* Exact (match to the last printed digit): line counts, cell sizes, means of s, F, Sh, R, the
  reading labels, and the "last words in m/g left out" counts. Printed digits: 3 decimals in
  T418c, 2 in T418c2.
* Draw-based (interval ends from page resampling): match if |own - target| <=
  4 * sqrt(SE_t^2 + SE_o^2) + half of the last printed digit. SE of an interval end from the
  resampling distribution with B draws, sd = its standard deviation: SE = sd * sqrt(.025*.975/B) /
  phi(1.96), phi(1.96) = .0584. SE_t = SE_o * sqrt(B_own / B_target), B_target read from the target
  code after the recount. R's interval is a ratio of two noisy cells, so the same rule is applied to
  its own bootstrap sd.
* Control count over plants or pours (x of 10): SE = sqrt(n pbar (1-pbar)) with
  pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2), n = 10; tolerance 4 * sqrt(SE_t^2 + SE_o^2) + .5.
  This is loose at n = 10 (about 9), so the control's call (found at the bar or not, FAIL/pass,
  tally of readings) must also follow.
* Where a call depends on Monte Carlo draws (plants, pours, resampled intervals), the report says so.

## Verdicts
* supported: every deciding value matches and the control outcomes and calls follow.
* refuted: one deciding value fails under that reading, with a concrete case (file:line in checks.csv).
* undecided: a check cannot run.
Unstated steps are plan defects, listed in README.md's table, not failing checks.

## Method order
1. `scripts/t1464_blind.py`: loader, line kinds, s per cell, F weighting, interval (own conventions;
   fill defined by me), output `blind_counts.csv`. No import of reviewed code.
2. Read the reviewed code. List every convention the reports left open. Re-run with those conventions
   (`t1464_recount.py`), and with the loader as it ran at logging time (letters inside {...} deleted)
   and the committed one (kept).
3. Plants: build own Latin and shuffled-word plants from the reports' names and the code's
   conventions; run controls first.
4. Two runs byte-identical (sha256 recorded).

Solver is not used (no `solver/target/release/anneal` call), so no solver revision is recorded.
Data: `dl/ivtff/ZL3b-n.txt` (sha256 bf5b6d4a...), `dl/ivtff/IT2a-n.txt` (sha256 7f27a8b0...).
