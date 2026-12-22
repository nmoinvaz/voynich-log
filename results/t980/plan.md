# T980 plan: replay of T544

Full replay, no subset. Written before any replay run.

One control step (B seed 630, p_w 1, p_h 0) took setup 1.9 s, generate 3.5 s, read 0.7 s; the reader
score matched the logged 99.70%. The run makes 23 texts and scores 22. Expected time: under 15 minutes.

Base: origin/main at 7226a2f8, research checkout at 816e49d8.

## Commands

From the worktree root. R=~/Source/voynich-research, DL=~/Source/voynich-log/dl, WORK a scratch folder,
OUT=$PWD/results/t980/replay/t544. results/t980/replay/t535 and t539 are uncommitted symlinks to
../../t535 and ../../t539, which the report script reads.

    PYTHONHASHSEED=0 OMP_NUM_THREADS=1 gtimeout 2700 nice -n 10 uv run -q --no-project python -P -s -B \
        scripts/t980_run.py scripts/t544_unit_spaces.py $R $DL/bible $WORK $DL $OUT $DL > $OUT/run.log 2>&1
    nice -n 10 uv run -q --no-project python -P -s -B scripts/t544_report.py $R $DL/bible $WORK $DL $OUT

scripts/t980_run.py holds the script's two-worker pool to one worker. No old script is changed or patched.
No extra packages.

## Compared

t544.json (all values), controls.md, t544.md, t544.svg, run.log (line order aside), the ten verdict texts
and layouts against results/t544, the grid texts against commit 92114a7, and every number in F616.
Verdict by the rule of issue #583.
