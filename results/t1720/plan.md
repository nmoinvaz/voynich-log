# T1720 plan: recount of T691 item 5 (no key at openings) by hand

Written before any count.

## Sources read so far

- results/t691/t691.md and plan.md, results/t678/t678.md and plan.md.
- The T691 and T678 rows of tasks.csv and the issue body.
- findings.csv rows F779, F808 and F809 (they repeat the report figures).
- No JSON, log or script of t691 or t678. Data file names under dl/ivtff.

## Two passes

1. Blind: my own loader and statistic from the documents above. Steps they leave open are guessed. Saved as blind.csv, committed and pushed.
2. Judged: after reading the reviewed code, its convention is taken for every unstated step (unstated.csv). The verdict is read on this pass (checks.csv). If logged values need the loader as it ran when T691 was logged, that loader judges and the committed loader is reported beside.

## Deciding values (ZL3b and IT2a, hands 1, 2, 3)

| Value | Kind | Tolerance |
|---|---|---|
| lines per hand (6) | count | exact |
| lines the key statistic uses (6) | count | exact |
| observed combined z (6) | draw-based | 4*sqrt(2)*s + .005 |
| planted keys found, of 20 (6) | draw-based | 4*sqrt(se_t^2 + se_own^2)*20 + .5 |
| gate outcome, found >= 16 (6) | outcome | same side |
| no hand positive for a key, z < 3 (6) | outcome | same side |
| call per reading: shared (2) | outcome | same word |

- s: standard deviation of my own observed z over 20 independent permutation seeds at the target's draw count (1000, or the count its code ran), per hand and reading. The same s stands for both runs.
- se = sqrt(p(1-p)/20). Where p is 0 or 1 in either run both se come from pbar = (hits_t + hits_own + 1)/(20 + 20 + 2).
- Where a value depends on set or dict order it is run under PYTHONHASHSEED 0 to 4 and judged by the spread.

Beside, not deciding: false positives, planted z range and median (to 4 SE where an SE can be formed, else shown), pooled combined z, hand 5 and A-minus-hand-1 line counts.

## Controls and abstain

- The planted key and the unplanted copies are run and reported before any observed z is computed.
- supported: every deciding value matches and the gate outcomes and calls follow. refuted: one fails, with the case. undecided: a check cannot run.
- Line counts differing from the target in the blind pass are traced to their cause before the judged pass.

## Data

dl/ivtff/ZL3b-n.txt, dl/ivtff/IT2a-n.txt. Python 3.14 standard library, one process at nice 10. No decoding of the manuscript.
