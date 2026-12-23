#!/bin/bash
# usage: t1653_run.sh PHASE DL SCRATCH SEED...
# Makes a phase in results/t1653 under hash seed 0, then again in SCRATCH under each SEED given,
# and compares byte for byte.
set -u
cd "$(dirname "$0")/.." || exit 1
phase=$1 dl=$2 scratch=$3
shift 3
env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1653.py "$phase" "$dl"
first=$?
echo "seed 0 $phase exit $first"
[ "$first" = 0 ] || exit "$first"
failed=0
for seed in "$@"; do
    again=$scratch/$phase-$seed
    mkdir -p "$again"
    for f in forecast.json control.json; do
        [ "$f" = "$phase.json" ] || [ ! -f "results/t1653/$f" ] || cp "results/t1653/$f" "$again/"
    done
    env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1653.py "$phase" "$dl" --out "$again"
    code=$?
    echo "seed $seed $phase exit $code"
    [ "$code" = 0 ] || exit "$code"
    for f in "$phase.json" "$phase.md"; do
        cmp "results/t1653/$f" "$again/$f" || failed=1
    done
done
echo "$phase differences: $failed"
exit $failed
