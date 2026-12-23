# T1024: replay plan for T408

## Command

Run once from the worktree root, script unchanged, seeds as written in it (408 for the draws, 405 for the planted pool):

    nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t408_last_lines_sized.py \
      ~/Source/voynich-research ~/Source/voynich-log/dl/bible \
      /private/tmp/claude-501/t1024_work ~/Source/voynich-log/dl \
      results/t1024/replay/t408.md \
      > results/t1024/replay/run.log 2> results/t1024/replay/err.log

No wrapper or patched copy: the script starts no worker pool.

## Run time

One timed step: loading 11 s, one draw of the Latin text 0.032 s. The run is 6 texts x 2 rows x 501 scores,
about 3.5 minutes on one process. Under 1 hour, so the replay is full. Cap: 30 minutes.

## Compared

- Every cell of the table and the three verdict lines in results/t408/t408.md.
- results/t408/run.log and err.log.
- The numbers, p-values and control calls in findings row F432.

## Rule (from the issue)

supported if every decisive number reproduces exactly (or files are byte-identical); refuted if a decisive number differs;
undecided if the script cannot run.
