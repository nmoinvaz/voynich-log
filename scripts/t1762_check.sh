#!/bin/bash
# usage: t1762_check.sh DL_DIR SCRATCH_DIR  (from the worktree root)
set -u
dl=$1 scratch=$2
for k in 0 1 2 3 4; do
    out=$scratch/seed$k
    for stage in control writers voynich; do
        PYTHONHASHSEED=$k nice -n 10 python3.14 -B -s -P scripts/t1762_run.py "$stage" "$dl" "$out"
        echo "seed $k $stage exit $?"
    done
    PYTHONHASHSEED=$k nice -n 10 python3.14 -B -s -P scripts/t1762_posthoc.py "$dl" "$out"
    echo "seed $k posthoc exit $?"
    for f in results/t1762/*.csv results/t1762/forecast.txt; do
        cmp "$f" "$out/${f##*/}"
        echo "seed $k cmp ${f##*/} exit $?"
    done
done
