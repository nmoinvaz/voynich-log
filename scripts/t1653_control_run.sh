#!/bin/bash
# usage: t1653_control_run.sh DL SCRATCH SEED...
# Makes the control in results/t1653 under hash seed 0, then again in SCRATCH under each SEED given,
# and compares byte for byte.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1 scratch=$2
shift 2
env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1653_control.py control "$dl"
first=$?
echo "seed 0 control exit $first"
[ "$first" = 0 ] || exit "$first"
failed=0
for seed in "$@"; do
    again=$scratch/control-fixed-$seed
    mkdir -p "$again"
    cp results/t1653/forecast.json "$again/"
    env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1653_control.py control "$dl" --out "$again"
    code=$?
    echo "seed $seed control exit $code"
    [ "$code" = 0 ] || exit "$code"
    for f in control.json control.md; do
        cmp "results/t1653/$f" "$again/$f" || failed=1
    done
done
echo "control differences: $failed"
exit $failed
