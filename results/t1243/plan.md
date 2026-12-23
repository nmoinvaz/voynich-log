# T1243 plan: replay T826

Issue 846. Written before any replay run.

## Scope

Full replay, no subset. One synthetic trial on a made-up inventory of the same
size took 0.04 s, so the 400 gate trials take about 16 s and the whole set of
commands well under 5 minutes of one process.

## Setup

Base commit: origin/main f4205b5d. The T826 scripts write into results/t826
next to their own folder. To leave them unchanged and keep the original results,
they run in a throwaway local clone of that commit, under /private/tmp/claude-501/,
with its copies of the five CSV files and status.txt moved aside first. No script
is edited or copied under a new name. No solver, pool or hash-seed drift is
involved. All seeds are the integers fixed in scripts/t826_position.py.

## Commands

From the clone root, with DATA=~/Source/voynich-log/dl and
PY="nice -n 10 uv run -q --no-project --with numpy python -I -B"
(numpy is not imported by these scripts):

    $PY scripts/t826_position.py $DATA
    $PY scripts/t826_gate.py $DATA
    $PY scripts/t826_gate.py $DATA --verify
    $PY scripts/t826_position.py $DATA --mutate=weights   # expected to exit nonzero
    $PY scripts/t826_position.py $DATA --mutate=ties      # expected to exit nonzero

## Comparison

The outputs go to results/t1243/replay/ and are compared byte for byte with
results/t826 (anchors, coverage, gate, toy, trials, status). Every number in
results/t826/README.md, results/t826/plan.md and the F911 row is then compared
with them. Decisive: negative calls and plant detections per B reading, the gate
status, and that no observed distance is computed. The rule is the issue's.
