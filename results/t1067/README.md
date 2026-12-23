# T1067: replay of T528 (F610)

**supported.** Every number T528 logged reproduces. control.json and control.log are byte-identical.
score.json and score.log differ only in the last digits of floating-point statistics.

Full replay, no subset. Committed scripts unchanged, their own seeds. No patched copy, no wrapper,
no worker pool. ZL3b-n.txt sha256 bf5b6d4a...ccafc, as T528's plan records.

## Compared numbers

| Number (F610 and results/t528) | Logged | Replayed | Match |
|---|---|---|---|
| pages / lines | 32 / 377 | 32 / 377 | yes |
| a control at 10%, p < .01 | 20/20 | 20/20 | yes |
| o control at 10% | 5/20 | 5/20 | yes |
| e-run control at 10% | 9/20 | 9/20 | yes |
| line-final control at 10% | 1/20 | 1/20 | yes |
| a control at f = 0, false alarms | 0/20 | 0/20 | yes |
| e-run at 15% (exploratory, "needs about 15%") | 18/20 | 18/20 | yes |
| line-final at 20% (exploratory, "over 20%") | 14/20 | 14/20 | yes |
| primary a, p / z | .73851 / -0.63609 | .73851 / -0.63609 | yes |
| primary o, p / z (control failed) | .65516 / -0.541 | .65516 / -0.541 | yes |
| primary e-run, p / z (control failed) | .64777 / -0.54608 | .64777 / -0.54608 | yes |
| primary final, p / z (control failed) | .95609 / -1.19956 | .95609 / -1.19956 | yes |
| a gap, hand 2 minus hands 3+5 | +.00094 | +.00094 | yes |
| planted 10% a shift | .012 | .012 | yes |
| gap as planted f ("about 0.8% of o") | .0078 | .0078 | yes |
| script verdict | refuted for a at >= 10% | same | yes |
| yardstick, block null, F 5 vs 2, 2 vs 3, 2 vs 5 | score.log | equal at printed precision, except 2 values at the 16th digit | yes |

## Differences

- score.json: 32 of 137 values differ, largest relative difference 7.6e-15. No p value, count or
  verdict differs.
- score.log line 12 (`EXPL F hand5 vs hand2`, unrounded floats): e-run obs
  `...5817932` -> `...5817934`, final obs `...627998947` -> `...627998948`.
- Likely cause: a different numpy build or BLAS (the old run was on a Linux sprite and records no
  version; this run used numpy 2.5.5 on macOS). Not tested.
- Nothing disagrees with the text of F610.

## Commands and exit codes

See plan.md for the full command line.

| Command | Exit | Time |
|---|---|---|
| t528_hands_10pct.py ... control | 0 | 193 s (loaded machine) |
| t528_hands_10pct.py ... score | 0 | 5 s |
| cmp control.json, control.log | 0 | |
| cmp score.json, score.log | 1 (last-digit floats) | |
| scripts/t1067_cmp.py (output in replay/compare.log) | 0 | |
