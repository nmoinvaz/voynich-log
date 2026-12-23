# T1201: replay of T562

**Verdict: supported.** T562's committed scripts reproduce every number in F629 and in `results/t562/`. The replay
ends at the same verdict, control-failed, on the same text (A, p_h .05, seed 774, 98.93%).

`t562.json`, `t562.md`, `controls.md`, `run.log` and all 80 texts and layouts are byte-identical. The graph differs
only in its machine-specs footnote.

## Commands

From the worktree root. WORK is an empty scratch folder. SLOTDL is set out in `plan.md`.

| Command | Step | Exit | Time |
|---|---|---:|---:|
| `sh scripts/t1201_run.sh WORK SLOTDL` | `t562_inner_lift_dose.py` | 0 | 106 s |
| same run | `t562_report.py`, first attempt | 1 | 1 s |
| `sh scripts/t1201_run.sh WORK SLOTDL report` | `t562_report.py` | 0 | 1 s |
| `python3.14 -I -B scripts/t1201_compare.py` | comparison, writes `compare.md` | 0 | - |

`steps.log` has the full argument lists.

## Script defect found

`t562_report.py` documents five arguments but needs six. It imports the run script, and through it
`t518_slot_target.py`, which reads `sys.argv[6]` at import (line 15). With five arguments it stops with `IndexError`
(`attempt1.log`). The wrapper passes SLOTDL as the sixth (`plan.md`, amendment 1). No script was changed.

## Note on F629

"Singletons stay at 77-78%" holds for the dose medians. Single texts range from 76.0% to 78.9%.

## Added files

- `scripts/t1201_time.py`, `t1201_run.sh`, `t1201_compare.py`. No old script is patched.
- `replay/texts.sha256`: hashes of the 40 texts and 40 layouts. The texts are over 100 kB and are not committed.

## Files

| File | Against | Result |
|---|---|---|
| controls.md | results/t562 | byte-identical |
| t562.json | results/t562 | byte-identical |
| t562.md | results/t562 | byte-identical |
| t562.svg | results/t562 | DIFFERS |
| run.log | results/t562 | byte-identical |
| 40 texts and 40 layouts | commit 403c154 | 80 of 80 byte-identical |
| seed 770 texts and layouts | results/t562 | 16 of 16 byte-identical |

t562.json: 2217 values (2035 numbers) in the old file, 2217 in the replay, 0 differ.

## Numbers quoted by the old task

F629 numbers are recomputed from the replayed `t562.json`. The B seed 770 row is checked against `t562.md`.

| Source | Number | Logged | Replay | Same |
|---|---|---|---|---|
| F629 | verdict | control-failed | control-failed | yes |
| F629 | texts under 99% | 1 of 40 | 1 of 40 | yes |
| F629 | failed text | A 0.05 774 | A 0.05 774 | yes |
| F629 | its reader share | 98.93% | 98.93% | yes |
| F629 | Spearman edge, B | .969 | .969 | yes |
| F629 | Spearman R, B | .969 | .969 | yes |
| F629 | Spearman split, B | .969 | .969 | yes |
| F629 | Spearman edge, A | .969 | .969 | yes |
| F629 | Spearman R, A | .969 | .969 | yes |
| F629 | Spearman split, A | .969 | .969 | yes |
| F629 | edge medians by p_h, B | .232/.305/.346/.416 | .232/.305/.346/.416 | yes |
| F629 | R medians by p_h, B | .128/.173/.201/.241 | .128/.173/.201/.241 | yes |
| F629 | split % medians by p_h, B | 22.5/29.6/34.4/41.0 | 22.5/29.6/34.4/41.0 | yes |
| F629 | edge medians by p_h, A | .118/.203/.251/.329 | .118/.203/.251/.329 | yes |
| F629 | split % medians by p_h, A | 17.0/20.6/27.2/34.4 | 17.0/20.6/27.2/34.4 | yes |
| F629 | edge, R, split rise at every step in every seed | True | True | yes |
| F629 | edge gain 0 to .2, bits | .17-.23 | .17-.23 | yes |
| F629 | split gain 0 to .2, points | 17-22 | 17-22 | yes |
| F629 | singletons, dose medians % | 77-78 | 77-78 | yes |
| F629 | edge at p_h .2, B/A | .42/.33 | .42/.33 | yes |
| F629 | Voynich edge, B/A | .25/.14 | .25/.14 | yes |
| F629 | A reader range % | 98.9-99.3 | 98.9-99.3 | yes |
| F629 | seed 680 and 750 controls byte-identical | 4 of 4 | 4 of 4 | yes |
| F629 | T518 controls | pass | pass | yes |
| F629 | B seed 770, p_h .2: edge/R/split % | 0.409/0.231/40.0 | 0.409/0.231/40.0 | yes |
| reading.md | points the failed text is under the bar | 0.07 | 0.07 | yes |
| reading.md | types per 10k fall and CV rises 0 to .2, every seed | True | True | yes |

Differences: 1. `t562.svg` differs on line 371 only, the footnote's machine specs:
`Apple M5, 32 GB, macOS 27.0.1` in `results/t562/t562.svg`, `Apple M5 Pro, 48 GB, macOS 27.2.1` in the replay.
The plan lists machine specs as not decisive.
