#!/bin/bash
# usage: t1653_seeds.sh DL SCRATCH SEED...
# Makes the score in SCRATCH under each SEED and compares it byte for byte with results/t1653.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1 scratch=$2
shift 2
failed=0
for seed in "$@"; do
    again=$scratch/score-$seed
    mkdir -p "$again"
    cp results/t1653/control.json "$again/"
    env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1653.py score "$dl" --out "$again"
    code=$?
    echo "seed $seed score exit $code"
    [ "$code" = 0 ] || exit "$code"
    same=yes
    for f in score.json score.md; do
        cmp "results/t1653/$f" "$again/$f" || { same=no; failed=1; }
    done
    echo "seed $seed identical: $same"
done
echo "score differences: $failed"
exit $failed
