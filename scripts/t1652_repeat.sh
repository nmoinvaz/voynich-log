#!/bin/bash
# usage: t1652_repeat.sh DL SCRATCH
# Scores twice more, then remakes every output under hash seeds 0-4, and compares with results/t1652.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1 scratch=$2 failed=0
for run in 1 2; do
    nice -n 10 python3.14 -I -B scripts/t1652_score.py "$dl" "$scratch/run$run"
    echo "run $run exit $?"
    for f in score.json score.md; do cmp results/t1652/$f "$scratch/run$run/$f" || failed=1; done
done
# the steps before the score write into results/t1652, so remake them in a copy
for seed in 0 1 2 3 4; do
    copy=$scratch/seed$seed
    mkdir -p "$copy/results/t1652" "$copy/results/t442"
    cp -R scripts "$copy/"
    cp results/t442/t442b_tables.json "$copy/results/t442/"
    for step in twins forecast control score; do
        env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s "$copy/scripts/t1652_$step.py" "$dl"
        echo "seed $seed $step exit $?"
    done
    for f in twins.json twins.md forecast.json forecast.md control.json control.md score.json score.md; do
        cmp results/t1652/$f "$copy/results/t1652/$f" || failed=1
    done
done
echo "differences: $failed"
exit $failed
