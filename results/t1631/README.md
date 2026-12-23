# T1631: does the scribe copy the twin form he sees in the line above?

**Verdict (IT2a, deciding): refuted.** Pooled over ch/sh, o/qo and t/k, vertical pairs agree in form
.5755 of the time against a null mean of .5634: excess +.0121, p = .0518 (above the .05 bar), from 5,135
pairs. The positive control passed first. The result is borderline: the p-value sits within one
Monte Carlo standard error (about .002) of the .05 line, and the verdict follows the fixed rule.

ZL3b (exploratory): mixed (excess +.0148, p = .0230, 5,202 pairs).

Plan, rule and bars: `plan.md` (unchanged since written; sha256 in `stamp.txt`, taken before the control
ran). Twin list: `twins.csv`, from type counts alone, fixed before any form above was computed.

## Positive control (scored first)

Copy: within each page the eligible lines were permuted whole among their slots (page mix and in-line
structure kept, vertical dependence removed); planted copies then let each lower token take its
partner's form with probability .10. 20 draws per arm, full rule, own 10,000-draw null each.

| Source | Planted passes (bar >= 18/20) | Unplanted passes (bar <= 1/20) | Mean excess planted | Mean excess unplanted | Result |
|---|---:|---:|---:|---:|---|
| IT2a | 20/20 | 0/20 | +.0465 | -.0015 | passed |
| ZL3b | 20/20 | 0/20 | +.0413 | -.0001 | passed |

Null SD of the pooled share is about .0074, so the planted margin is about 6 SD. Files:
`control_IT2a.csv/.txt`, `control_ZL3b.csv/.txt`.

## Deciding values (IT2a, line directly above)

| Value | Observed | Bar | Met |
|---|---:|---|---|
| Vertical pairs, pooled | 5,135 | >= 300 | yes |
| Excess (share .5755 - null mean .5634) | +.0121 | > 0 | yes |
| p (10,000 re-pairings, seed 1631) | .0518 | < .01 for supported; > .05 refutes | refuted (p > .05) |

By class (not deciding):

| Class | Pairs | Share | Null mean | Excess | p |
|---|---:|---:|---:|---:|---:|
| ch/sh | 1,386 | .5534 | .5450 | +.0084 | .272 |
| o/qo | 2,090 | .5746 | .5543 | +.0204 | .035 |
| t/k | 1,659 | .5949 | .5904 | +.0045 | .362 |
| pooled | 5,135 | .5755 | .5634 | +.0121 | .052 |

Line two above (not deciding), IT2a:

| Class | Pairs | Excess | p |
|---|---:|---:|---:|
| ch/sh | 1,004 | +.0168 | .149 |
| o/qo | 1,532 | +.0428 | .0006 |
| t/k | 1,187 | -.0105 | .763 |
| pooled | 3,723 | +.0189 | .0127 |

ZL3b (exploratory) is in `scores_ZL3b.csv`: line above pooled +.0148, p .023; o/qo +.0201, p .031;
line two above pooled +.0211, p .0072, o/qo +.0452, p .0001. Full IT2a rows in `scores_IT2a.csv`.

## What the numbers say

The excess is small, positive and mostly o/qo. It is no larger for the line directly above than for
the line two above, so a glance at the line just above does not explain it. The null draws its
replacement line from the whole page, not the same paragraph, so a habit that holds within a paragraph
(a stretch of o or qo spelling) would give the same small excess without any copying.

## Determinism

`score` was run once into `results/t1631` and again with PYTHONHASHSEED 0, 1, 2, 3 and 4 into scratch
folders, for both sources: all 20 output files (scores and verdict, 5 seeds x 2 sources) are
byte-identical to the stored ones, so the spread is zero. `control` was rerun for both sources
(PYTHONHASHSEED 3) and is byte-identical too.

## Commands and exit codes (from the worktree root, `dl` = data folder DL)

| Command | Exit |
|---|---:|
| `nice -n 10 python3 -I -B -u scripts/t1631_run.py dl twins IT2a results/t1631` (writes both sources) | 0 |
| `sha256sum plan.md twins.csv > results/t1631/stamp.txt` (before the control) | 0 |
| `nice -n 10 python3 -I -B -u scripts/t1631_run.py dl control IT2a results/t1631` | 0 |
| `nice -n 10 python3 -I -B -u scripts/t1631_run.py dl control ZL3b results/t1631` | 0 |
| `nice -n 10 python3 -I -B -u scripts/t1631_run.py dl score IT2a results/t1631` | 0 |
| `nice -n 10 python3 -I -B -u scripts/t1631_run.py dl score ZL3b results/t1631` | 0 |
| score, both sources, PYTHONHASHSEED 0 to 4, scratch output (10 runs) | 0 |
| control, both sources, PYTHONHASHSEED 3, scratch output (2 runs) | 0 |

Each score run takes about 30 s; each control about 5 min. At most 2 processes at once.

## Where the plan fell short or was loose

* Nothing was changed after a value was seen. The first control launch was cut short by a piped `head`
  after 3 draws; it was relaunched in full and its partial output was not used.
* The task agent could not commit or push. `plan.md` and `twins.csv` were written and hashed
  (`stamp.txt`) before the control ran, but the commit and push the acceptance asks for are for the
  coordinator to do.
* Open choices fixed in the plan: first alternative of `[a:b]`, gaps read as spaces, mid-line tokens
  only on both lines, lines of at least 4 words, nearest-partner ties to the leftmost, types ambiguous
  inside a class dropped, a type in two classes counted once per class in the pooled share.
* Twin counts (18, 23, 22 pairs in IT2a) are from IT2a's own type counts; T1607's GC2a counts were
  19, 23 and 25.
