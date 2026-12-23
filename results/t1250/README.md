# T1250: replay of T916 (#853)

**Supported.** T916's scripts, rerun unchanged on the current data, reproduce every decisive number. All 16 committed result files (CSVs, `verdict.txt`, `t916.svg`) are byte-identical. T916 stays control-failed.

Full replay, no subset, one process at nice 10, about 15 minutes. Python 3.14.7, numpy 2.5.5. No solver.

## Compared numbers
| Quantity | Logged | Replayed | Match |
|---|---|---|---|
| Natural stretches called quota, G Q C Y N L (of 190, bar 9) | 13, 24, 26, 31, 19, 18 | 13, 24, 26, 31, 19, 18 | yes |
| Re-dealt copies called quota (of 1,900, bar 30) | 4, 3, 4, 1, 3, 0 | 4, 3, 4, 1, 3, 0 | yes |
| B gate rows passing | 72 of 72 | 72 of 72 | yes |
| A gate rows info-FAIL | 26 of 72 | 26 of 72 | yes |
| B gate ranges (README table, 6 rows x 2 readings) | as filed | same | yes |
| R and interval, B, G (IT2a, ZL3b) | 1.074, 1.102 | 1.074, 1.102 | yes |
| Q | 1.157, 1.161 | 1.157, 1.161 | yes |
| C (p .0017, .0005) | .912, .905 | .912, .905 | yes |
| Y | 1.179, 1.183 | 1.179, 1.183 | yes |
| N | 1.070, 1.085 | 1.070, 1.085 | yes |
| L | 1.082, 1.113 | 1.082, 1.113 | yes |
| Pooled | 1.083, 1.094 | 1.083, 1.094 | yes |
| Bible 5/50/95% per class | README table | same | yes |
| A: Y and L clustered, R | 1.17 to 1.24 | 1.172 to 1.238 | yes |
| Timm and Naibbe quota calls, per class | 0 of 21 | 0 of 21 | yes |
| Timm and Naibbe pooled R | .94 to 1.16 | .940 to 1.161 | yes |
| Timm and Naibbe class medians | 1.07 to 1.17 | 1.068 to 1.174 | yes |
| Dante C, N clustered | 1.17, 1.16 | 1.173, 1.160 | yes |
| Paragraph-first removed, B C | .90 to .90 | .905, .899 | yes |
| G share, B and A | .06 to .07, .12 | .064 to .068, .123 to .125 | yes |
| A lines | about 880 | 879, 891 | yes |
| Verdict | control-failed (B reading: refuted) | same | yes |
| Plant pilot, 200 copies, B cells | pass every bar | pass every bar | yes |

Full output of the comparison: [`compare.txt`](compare.txt).

## Text that disagrees with T916's own files
None of these changes a verdict. The replay gives the same values as the old files.

1. `findings.csv:1007` (F1006): "re-dealt copies 3 to 4 of 1,900 quota". `results/t916/controls.csv:3,5,7,9,11,13` give 4, 3, 4, 1, 3, 0, so 0 to 4.
2. `findings.csv:1007` and `results/t916/README.md:3`: "Q, Y and L clustered" (R 1.08 to 1.18). `results/t916/scores.csv:14,28` call L "even" (R 1.0824, 1.1130, under the 1.12 bar). Only Q and Y are clustered in B.
3. `results/t916/README.md:28`: Bible B stretches "run R .79 to 1.5". That is the span of the per-class 5% to 95% values (.793 to 1.463). The full range in `controls_stretches.csv` is .745 to 1.807.
4. `results/t916/README.md:57` (Deviation 7): A info-FAILs are "mostly the 'even' reachability". `gates.csv` has 12 of 26 on that gate, 7 on the quota plant and 7 on the cluster plant.

## History
`cb9fa10f` (gates and controls before any manuscript R) exists on `origin/runs/i519-t916`, not on main. Its 12 result files equal the ones on main, and its script differs from main's only in the two score lines named under Deviations.

## Commands
From the worktree root:

    gtimeout 3600 scripts/t1250_run.sh        # exit 0
    python3 -I -B scripts/t1250_compare.py    # exit 0

| Step | Exit | Seconds |
|---|---|---|
| reader | 0 | 0 |
| gates 0 to 3 | 0 | 85, 78, 84, 81 |
| controls k/4 | 0 | 77, 92, 83, 105 |
| merge, det | 0 | 1, 0 |
| score | 0 | 37 |
| beside | 0 | 118 |
| graph | 0 | 0 |
| dry 1, dry 3 | 0 | 27, 27 |

## Setup notes
* No old script was changed or patched.
* This machine has `dl/bible/` and no `dl/bible-corpus/`. The wrapper links a scratch DL folder whose `bible-corpus/bibles` points to `dl/bible`. The identical controls show no difference.
* `det` here compares the replay with T916's committed files, not two runs of the replay.
* Inputs from `~/Source/voynich-research` at `816e49d8`.
* No replayed file is over 100 kB, so there is no `texts.sha256`.
