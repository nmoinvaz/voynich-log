# T1080 plan: replay of T563

Issue #683. Written before the replay run.

## Scope

Full replay: 4 controls and all 40 texts (p_h 0, .05, .1, .2; sections A and B; seeds 780-784). No subset.

## Commands

From the worktree root, DL=~/Source/voynich-log/dl, OUT=results/t1080/replay, WORK a scratch folder under /private/tmp.

    PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --with numpy python -P -s -B \
      scripts/t1080_t563_inner_lift_rerun.py ~/Source/voynich-research $DL/bible $WORK $DL $OUT $DL > $OUT/run.log
    uv run -q --no-project --with numpy python -P -s -B scripts/t563_report.py $OUT

`-P -s -B` and PYTHONHASHSEED=0 are the flags the script's usage line states. `-I` is not used: the script asserts
that the environment is not ignored.

The only change: `scripts/t1080_t563_inner_lift_rerun.py` is a sed copy of `t563_inner_lift_rerun.py` with
`ctx.Pool(2, ...)` set to `ctx.Pool(1, ...)` in both places. The report script runs unchanged.

## Time

One control job (p_h 0, seed 680, B; `scripts/t1080_time.py`): setup 3.6 s, generate 11.9 s, read 7.4 s.
Expected for 44 jobs: about 15 minutes. Time cap 60 minutes. The timing run wrote no result file and printed no
measure. The solver binary is not called.

## Compared

- every value in `results/t563/t563.json`, `t563.md`, `controls.md` and `run.log`;
- the 16 seed-780 text and layout files in `results/t563/`, byte for byte;
- the other 64 text and layout files on branch `sprite/t563` at c84f101, byte for byte;
- every number in findings row F641.

The rule is the issue's.
