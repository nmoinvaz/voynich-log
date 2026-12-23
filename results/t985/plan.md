# T985 plan: replay T546

Written and committed before any replay run. Issue #588. Rule: the issue's.

## Scope

Full replay, no subset: the controls, 24 fit-grid texts (seeds 480-482) and 20 verdict texts (seeds 680-684), both arms.
On origin/main at 05533742, research checkout 816e49d8.

## Commands

From the worktree root. `R=~/Source/voynich-research`, `DL=~/Source/voynich-log/dl`,
`OUT=$PWD/results/t985/replay/t546`, `WORK` a scratch folder. `results/t985/replay/t544` is an uncommitted symlink
to `../../t544`, which the report reads beside OUTDIR.

    PYTHONHASHSEED=0 OMP_NUM_THREADS=1 gtimeout 10800 nice -n 10 uv run -q --no-project python -P -s -B \
        scripts/t971_run.py scripts/t546_final_pen_lift.py $R $DL/bible $WORK $DL $OUT $DL > $OUT/t546.log 2>&1
    nice -n 10 uv run -q --no-project python -P -s -B scripts/t546_report.py $R $DL/bible $WORK $DL $OUT

Old scripts run unchanged. `python -I` is not used: the old script needs `PYTHONHASHSEED=0` and asserts that the
environment is read. No extra packages. `scripts/t971_run.py` (existing) holds the two-worker pool to one worker.

## Expected time

Small step (one B text, seed 680, half arm): setup 2.0 s, written 5.4 s, read 7.6 s. 44 texts plus controls and scoring:
about 20 minutes on one worker, more at the current load (about 100 on 10 cores). Cap: 3 hours.

## Compared

`t546.json`, `t546.md`, `controls.md`, `t546.svg` and the 20 verdict texts (lines and layout) against `results/t546/`.
The 24 fit-grid texts against branch `agent/t546-final-pen-lift` at 1b8a1d8 (`results/t546/TEXTS.md`).
Every number in `t546.md`, its Reading section, `TEXTS.md` and F620.
