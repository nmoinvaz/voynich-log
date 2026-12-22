# T905 · Independent recount of T898's label ? marks

**Supported.** Every row of results/t898/score.csv reproduces from the stated rule
with a fresh implementation (scripts/t905_recount.py), once the unstated parse
steps are read from the reviewed loader. 78 of 78 field comparisons pass; none fail.

## What was done
The recount was written from t898/plan.md and README.md only ([plan](plan.md)). It
reads ZL3b-n.txt and IT2a-n.txt, splits words, flags `?`, strata by page and glyph
length, then computes the exact conditional tail by convolution, expected flags and
the MH odds ratio. The reviewed code was read afterwards for unstated steps only.

## Results
Counts exact; expected and MH to six decimals; p to 3 significant figures (checks.csv).

| Reading | Arm | Label flags | Running flags | Expected | MH | Upper p | Match |
|---|---|---:|---:|---:|---:|---:|---|
| ZL3b | all | 16/198 | 19/514 | 11.538073 | 2.093310 | .0336 | yes |
| ZL3b | no fRos | 11/89 | 17/485 | 5.959829 | 3.006046 | .0104 | yes |
| IT2a | all | 18/138 | 27/599 | 12.755436 | 2.868007 | .0158 | yes |
| IT2a | no fRos | 18/138 | 27/599 | 12.755436 | 2.868007 | .0158 | yes |

Coverage (21/1,180, 98/34,878, 23/1,046, 80/34,491), cells and informative strata
also match, as does the numeric-pages arm. The exact tail agrees with exhaustive
enumeration on 279 random toys (toy.txt). Nothing here uses Monte Carlo; the
T898 control simulation (trials.csv) was not rerun.

## Unstated steps ([unstated.csv](unstated.csv))
The plan leaves these to T442's loader, so they are plan defects, not failures:
L/P taken as locus-type letter, locus signs including `!`, glyph units, `[a:b]`
first branch, `{..}` contents kept, comments dropped, `@nnn;` and apostrophe words
dropped by the `[a-z?]+` filter, `?` as one unit added to the length.

A first pass without `!` as a locus sign missed one IT2a label (`?ds??o`,
dl/ivtff/IT2a-n.txt:3842) and gave IT2a 1,045 labels, 17/137 flags, p .0297. This
was the only mismatch, and the reviewed code handles it. The plan does not say that
label loci carry that sign.

## Sensitivity (exploratory, [sensitivity.csv](sensitivity.csv))
All variants keep p below .05 and move the counts. Dropping digraph units
gives ZL .0300 / IT2a .0085. Taking `[a:b]` second branches gives ZL 1,181 labels and
p .0371. Leaving `?` out of the length, as the T898 pilot did, gives p .0012 / .0009.
The verdict does not depend on these readings, but the counts do.

## Failing cases
None.

## Files
scripts/t905_recount.py, t905_sens.py, t905_toy.py; results/t905/plan.md, checks.csv,
unstated.csv, sensitivity.csv, toy.txt, README.md.
