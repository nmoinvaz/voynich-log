# T1211: replay of T723

**Supported.** A full replay of T723 reproduces every compared number.
gate.md, tables.md and t723.svg are byte-identical to results/t723/.
No replayed file that has an original differs from it.

The other replayed files (fixture.txt, graph.txt, mutate_*.txt) have no
committed original. The home folder is written as ~ in the fault traces.

[Plan](plan.md) · [Compared numbers](compare.md) (50, all matching; also below)

## Commands and exit codes

From the worktree root at nice -n 10, one process, about 12 s in all.
`py` and `clean` are defined in the plan. Output goes to results/t1211/replay/.

| Command | Exit | Result |
|---|---:|---|
| `clean fixture` | 0 | no output |
| `clean gate` | 0 | gate.md identical |
| `clean score` | 0 | tables.md identical; its gate byte check passed |
| `py scripts/t1211_t723_graph.py` | 0 | t723.svg identical |
| `clean fixture --mutate=comma` | 1 | agreement Uncertain |
| `clean fixture --mutate=page` | 1 | page draws |
| `clean fixture --mutate=sign` | 1 | planted sign |
| `clean fixture --mutate=tie` | 1 | decision rule |
| `clean score --mutate=gate` | 1 | gate changed |
| `py scripts/t1211_check.py` | 0 | 50 compared, 0 differ |

The five faults stop where the old README says they do.

Inputs: voynich-research at 816e49d8, ~/Source/voynich-log/dl, and the
ledger at origin/main a2e3a41b. Python 3.14.7, NumPy 2.5.5 (the old run used
another virtual environment). No solver, worker pool or hash-seed drift.

scripts/t1211_t723_graph.py changes one line of scripts/t723_graph.py, the
folder it reads and writes.

## Notes on the text

No number disagrees, and no rounding slip was found.

F812 cites the gate commit 8d159758. It is not an ancestor of main, which holds
T723 as one commit (7999ef55). It remains on origin/agent/t723-clean-lines,
two minutes before the score commit 291615ba. gate.md there is identical to
main's. scripts/t723_clean.py differs only by the report function added for
scoring.

## Compared numbers

| Source | Item | Logged | Replayed | Match |
|---|---|---|---|---|
| README table | A continuing last, clean / eligible | 168/829 | 168/829 | yes |
| README table | A continuing last, clean share | 20.27% | 20.27% | yes |
| README table | A continuing last, hits | 1 | 1 | yes |
| README table | A continuing last, full D | +.011 | +.011 | yes |
| README table | A continuing last, clean D | +.150 [.002, .309] | +.150 [.002, .309] | yes |
| README table | A continuing last, remaining D | −.024 [−.115, .059] | −.024 [−.115, .059] | yes |
| README table | A continuing first, clean / eligible | 168/813 | 168/813 | yes |
| README table | A continuing first, clean share | 20.66% | 20.66% | yes |
| README table | A continuing first, hits | 7 | 7 | yes |
| README table | A continuing first, full D | +.181 | +.181 | yes |
| README table | A continuing first, clean D | +.020 [−.132, .180] | +.020 [−.132, .180] | yes |
| README table | A continuing first, remaining D | +.223 [.135, .312] | +.223 [.135, .312] | yes |
| README table | A paragraph last, clean / eligible | 27/137 | 27/137 | yes |
| README table | A paragraph last, clean share | 19.71% | 19.71% | yes |
| README table | A paragraph last, hits | 6 | 6 | yes |
| README table | A paragraph last, full D | +.465 | +.465 | yes |
| README table | A paragraph last, clean D | +.634 [.141, 1.109] | +.634 [.141, 1.109] | yes |
| README table | A paragraph last, remaining D | +.423 [.246, .614] | +.423 [.246, .614] | yes |
| README table | B continuing last, clean / eligible | 205/1,432 | 205/1,432 | yes |
| README table | B continuing last, clean share | 14.32% | 14.32% | yes |
| README table | B continuing last, hits | 10 | 10 | yes |
| README table | B continuing last, full D | −.245 | −.245 | yes |
| README table | B continuing last, clean D | −.417 [−.543, −.293] | −.417 [−.543, −.293] | yes |
| README table | B continuing last, remaining D | −.216 [−.277, −.157] | −.216 [−.277, −.157] | yes |
| README table | B continuing first, clean / eligible | 205/1,414 | 205/1,414 | yes |
| README table | B continuing first, clean share | 14.50% | 14.50% | yes |
| README table | B continuing first, hits | 2 | 2 | yes |
| README table | B continuing first, full D | +.148 | +.148 | yes |
| README table | B continuing first, clean D | +.194 [.089, .311] | +.194 [.089, .311] | yes |
| README table | B continuing first, remaining D | +.140 [.078, .202] | +.140 [.078, .202] | yes |
| README table | B paragraph last, clean / eligible | 93/420 | 93/420 | yes |
| README table | B paragraph last, clean share | 22.14% | 22.14% | yes |
| README table | B paragraph last, hits | 5 | 5 | yes |
| README table | B paragraph last, full D | +.265 | +.265 | yes |
| README table | B paragraph last, clean D | +.009 [−.210, .238] | +.009 [−.210, .238] | yes |
| README table | B paragraph last, remaining D | +.338 [.232, .435] | +.338 [.232, .435] | yes |
| README text | A clean / all lines | 364 of 1,557 | 364 of 1,557 | yes |
| README text | B clean / all lines | 385 of 2,467 | 385 of 2,467 | yes |
| README text | required detections | 16 in 20 trials | 16 in 20 trials | yes |
| README text | uncertain spaces exclude the most lines (A, B) | yes | yes | yes |
| README text | missing loci in eligible samples | 0 | 0 | yes |
| F812 | eligible clean share range | only 14-22% of lines are clean | only 14-22% of lines are clean | yes |
| F812 | A clean / eligible | A continuing 168/829, paragraph-final 27/137 | A continuing 168/829, paragraph-final 27/137 | yes |
| F812 | B clean / eligible | B continuing 205/1,432, paragraph-final 93/420 | B continuing 205/1,432, paragraph-final 93/420 | yes |
| F812 | gate hits range | gate hits 1-10 of 20 | gate hits 1-10 of 20 | yes |
| F812 | B continuing last | -.417, interval -.543 to -.293, against -.216 | -.417, interval -.543 to -.293, against -.216 | yes |
| F812 | A continuing first | (+.020 against +.223) | (+.020 against +.223) | yes |
| F812 | B paragraph last | (+.009 against +.338) | (+.009 against +.338) | yes |
| F812 | B continuing first | B continuing first +.194 clean against +.140 | B continuing first +.194 clean against +.140 | yes |
| F812 | A paragraph last | A paragraph last +.634 clean (27 lines) | A paragraph last +.634 clean (27 lines) | yes |
