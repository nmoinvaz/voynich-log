# T1001 plan: replay of T541

Full replay, no subset. Written before any replay run.

One timing step on a loaded machine (load about 58): setup 2.2 s, one B text 3.6 s, its reading 2.1 s,
its T448 measure 33 s. The run makes 28 texts plus the control and scores 28. Expected time: 20 to 50
minutes, under one hour.

Base: origin/main at 9b0e396a, research checkout at 816e49d8, Python 3.14.7.

## Commands

From the worktree root. R=~/Source/voynich-research, DL=~/Source/voynich-log/dl, WORK a scratch folder,
OUT=$PWD/results/t1001/replay/t541. results/t1001/replay/t539 is an uncommitted symlink to ../../t539,
which the report script reads. Seeds and arguments are the scripts' own.

    PYTHONHASHSEED=0 OMP_NUM_THREADS=1 gtimeout 7200 nice -n 10 uv run -q --no-project python -P -s -B \
        scripts/t1001_run.py scripts/t541_regular_joins.py $R $DL/bible $WORK $DL $OUT $DL > $OUT/run.log 2>&1
    nice -n 10 uv run -q --no-project python -P -s -B scripts/t541_report.py $R $DL/bible $WORK $DL $OUT
    nice -n 10 uv run -q --no-project python -P -s -B scripts/t541_voynich_pairs.py $R $DL/bible $WORK $DL $OUT

scripts/t1001_run.py holds the script's two-worker pool to one worker. No old script is changed or patched.
No extra packages.

## Compared

t541.json (all values), controls.md, t541.md (without its hand-added Exploratory section), that section
against the t541_voynich_pairs.py output, t541.svg, run.log (line order aside), the ten verdict texts and
layouts against results/t541, the 36 grid files against commit 282f0f6, and every number in F613.
Verdict by the rule of issue #604.
