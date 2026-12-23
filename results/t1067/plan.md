# T1067 plan: replay T528 (F610)

Written before any replay output.

## Scope

Full replay, no subset: all 10 control runs of 20 draws (including the 4 exploratory ones), then the
full scoring. Committed scripts run unchanged, with their own seeds. No patched copy. No worker pool.

## Commands (from the repository root of this worktree)

The old result has no recorded command line. The arguments follow the script's usage line
`REPO BIBLES WORK DL OUT [control|score|all]`, and the two old logs show two invocations.

    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
    for m in control score; do
      nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t528_hands_10pct.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible "$WORK" ~/Source/voynich-log/dl \
        results/t1067/replay $m > results/t1067/replay/$m.log
    done

`$WORK` is a scratch folder outside the repository. numpy is 2.5.5 (the old version is not recorded).

## Expected run time

One control draw (page matrices plus 20,000 relabelings) took 0.127 s. 200 draws plus scoring: under
2 minutes. Time cap 30 minutes per command.

## Comparison

`cmp` of control.json, control.log, score.json, score.log against results/t528/, then every number in
findings row F610 against the replayed files. The verdict follows the issue's rule.
