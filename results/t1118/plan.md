# T1118 plan: replay of T718 on its own committed scripts

Written before any replay run. Rule: the body of #721 (fixed).

## Commands

One wrapper, `scripts/t1118_run.sh`, calls T718's scripts unchanged. No old script is patched or copied.
R = `~/Source/voynich-research`, D = `~/Source/voynich-log/dl`, S = this worktree's `scripts/`, OUT = `results/t1118/replay/`.
Python commands run from R as `nice -n 10 uv run -q --no-project --with numpy python -I -B`.

| Step | Command | Processes |
|---|---|---:|
| repro | `t689_hands.py . D/bible S D OUT repro {ZL3b,IT2a}` | 1 |
| pooled check | `t718_explore.py . D/bible S D` | 1 |
| calibration | `t718_calib.sh R D OUT READING ITEM LANG`, 8 jobs (ZL3b and IT2a, items 1 and 3, A and B) | 2 |
| expected | `t718_expected.py OUT` | 1 |
| gates | `t718_run_gate.sh R D OUT "ZL3b IT2a" 2`, 20 cells | 2 |
| score | `t718_score.py . D/bible S D OUT {observed,explore} {ZL3b,IT2a}` | 2 |
| report and graph | `t718_report.py OUT` | 1 |

Inputs copied from `results/t718/` into OUT: `plan.md` and `plan.sha256`, which the score phase checks. T689's committed
`score_*.json` and `sizes_*.json` are read in place, as T718 did. Seeds and arguments are the scripts' own.

Not run: `t718_xgate.py`. `results/t718/` holds no `gate_*_x1.json` and neither the report nor F873 quotes one, so there is nothing
to compare.

## Scope and run time

The full replay, nothing left out. Measured on this machine at load 17 on 18 cores (`scripts/t1118_time.py`, prints seconds only):

| One evaluation | Seconds |
|---|---:|
| item 3, hand 3 B | 1.6 |
| item 1, hand 3 B | 0.6 |
| item 3, pooled A | 1.5 |
| item 1, pooled A | 0.6 |
| item 3, pooled B | 3.3 |
| item 1, pooled B | 0.6 |

Counted over T718's evaluations (about 2,600 item 1 and 400 item 3 in calibration, 240 and 320 in the gates), plus scoring,
this is about 55 minutes of one process, about 30 minutes on two. It is under the 1 hour line, so no subset is declared. The
margin is small. If the run goes past 1 hour it runs to the end anyway: nothing is dropped after output is seen.

## Comparison and verdict

`scripts/t1118_compare.py`: byte compare of every file under `results/t718/` that a script writes; every JSON value; log lines
with time suffixes removed; the numbers quoted in REPORT.md, plan.md's addenda and F873 recomputed from the replayed files.
Decisive: F873's numbers and calls. Supported, refuted or undecided as the issue states.

## Versions

Python 3.14.10, numpy 2.5.5, arm64 macOS. voynich-research 816e49d. `ZL3b-n.txt` sha256 `bf5b6d4a...`, `IT2a-n.txt` `7f27a8b0...`.
T718's scripts and the modules they import are unchanged since T718's result commit e082184f (`git diff` shows no modified
file under `scripts/`). No T718 script calls the solver. It was built anyway at solver commit 73d38a1c, VOYNICH_APPROX unset.
