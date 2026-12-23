# T1684 plan: independent recount of T1631 (copying the twin form from the line above)

Written before any count. Review only, Python standard library. No decoding. Solver not used
(`git log -1 --format=%h -- solver` = 7fcf281). Data: `dl/ivtff/IT2a-n.txt`, path passed as argument.

## Inputs read before counting

`results/t1631/README.md`, `results/t1631/plan.md`, `results/t1607/plan.md`, `results/t1600/plan.md`,
and the T1607, T1631 and T1684 rows of `tasks.csv`. No t1631, t1607 or t1600 script is opened, imported
or run before `blind.csv` is saved (none is in this worktree's `scripts/`).

## Own readings of steps the reviewed text leaves open (declared before counting)

| Step | Own reading |
|---|---|
| Lower line | eligible (4+ kept words) paragraph line with a line above in its paragraph, and that line above eligible too |
| Line above | previous P-record line of the same paragraph, in file order; if ineligible there is no pair (variant B keeps such lower lines in the null set) |
| Offset 2 | the line two back in the same paragraph, same eligibility reading |
| `\|r1 - r2\| <= 0.15` | exact rational arithmetic (variant: binary floats) |
| Nearest, ties | smallest difference (exact), ties to the leftmost upper token |
| Planting loop | lines top to bottom, classes ch/sh, o/qo, t/k within each line; partner read from the current (already planted) upper line |
| Null candidates | eligible lines of the page, any paragraph, minus the lower line and its true upper line; uniform draw |
| Twin list | counted on the original types; a type that is A in one pair and B in another is dropped with its pairs |
| `<@H=n>` inline tag | removed like any tag |
| Own run counts | 200,000 null draws for the observed score (4 processes x 50,000, seeds 1631+k); 10,000 per control copy |

Braces, apostrophes, `[a:b]`, `!` and `@NNN;` do not occur in IT2a P-lines, so the loader-era question
(letters inside `{...}`) cannot change IT2a. Only `?` drops words.

## Tolerances (target = T1631 README)

Exact values: must match every printed digit.
Draw values: |own - target| <= 4*sqrt(SE_t^2 + SE_o^2) + half the last printed digit.
Target SEs: p, SE = sqrt(p(1-p)/10000). Null mean share: SE .0074/sqrt(10000)... the per-draw SD of S is
about .0074, so the mean of 10,000 draws has SE .000074. Own SD is measured. Control mean excess: SE =
SD(excess over copies)/sqrt(20), own SD used for both. Gates: pass counts at 0, 20 or one from them use the
pooled-value SE with n = 20 each.

| Row | Target | Kind | Deciding |
|---|---|---|---|
| twin pairs ch/sh, o/qo, t/k | 18, 23, 22 | exact | yes |
| vertical pairs ch/sh, o/qo, t/k, pooled | 1,386; 2,090; 1,659; 5,135 | exact | yes (pooled), class rows not |
| observed share pooled | .5755 | exact | yes |
| null mean pooled | .5634 | draw | yes |
| excess pooled | +.0121 | draw (null mean) | yes |
| p pooled | .0518 | draw | yes |
| call (p > .05 -> refuted) | refuted | follows from p | yes |
| control planted passes | 20/20 (bar 18) | gate, draw | yes |
| control unplanted passes | 0/20 (bar 1) | gate, draw | yes |
| control mean excess planted / unplanted | +.0465 / -.0015 | draw | no |
| class shares, null means, excess, p | README table | exact / draw | no |
| line two above pairs 1,004; 1,532; 1,187; 3,723 | exact | no |
| line two above excess, p | README table | draw | no |

A deciding draw value that falls outside tolerance refutes the reproduction. The call is judged by my
own p with its Monte Carlo error: if my p interval straddles .05 the call is reported as not separable
from the target's by this recount, and the row passes only if the call matches.

Hash seeds 0 to 4: no set or dict order enters my result (sorted lists); I run the observed pair counts
under all five and report the spread.
