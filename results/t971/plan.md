# T971 plan: replay T543

Written and committed before any replay run. Issue #574. Rule: the issue's.

## Scope

Full replay: all 20 texts (Italian and Pliny from book 20, A and B, seeds 650-654) and both controls. No subset.

## Commands

From the worktree root. `R=~/Source/voynich-research`, `DL=~/Source/voynich-log/dl`, `OUT=$PWD/results/t971/replay/t543`,
`WORK` a scratch folder. `results/t971/replay/t533` is a symlink to `results/t533`, which the old scripts read
beside OUTDIR (not committed).

    PYTHONHASHSEED=0 OMP_NUM_THREADS=1 nice -n 10 uv run -q --no-project python -P -s -B scripts/t971_run.py \
        scripts/t543_own_model.py $R $DL/bible $WORK $DL $OUT $DL > $OUT/t543.log 2>&1
    nice -n 10 uv run -q --no-project python -P -s -B scripts/t543_report.py $R $DL/bible $WORK $DL $OUT
    nice -n 10 uv run -q --no-project python -P -s -B scripts/t543_graph.py $PWD/results/t971/replay

Old scripts run unchanged. `python -I` is not used: the old script needs `PYTHONHASHSEED=0` and asserts that the
environment is read. No extra packages.

`scripts/t971_run.py` is not a patched copy. It runs the old script with its two-worker pools held to one worker,
for the one-process limit on this machine.

## Expected time

Small step (Latin Bible seed 600, B): setup 2.7 s, one text made 10.6 s, measured 10.0 s.
Controls and 20 texts twice over: about 12 minutes on one worker. Cap: 45 minutes.

## Compared

`t543.json`, `t543.md`, `controls.md`, `t543.svg`, the eight seed-650 files and `t543.log` against `results/t543/`.
Every number in `t543.md`, its Reading section and F614, recomputed from the replayed `t543.json`.
