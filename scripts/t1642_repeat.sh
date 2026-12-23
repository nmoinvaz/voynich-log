#!/bin/bash
# usage: t1642_repeat.sh DL SCRATCH
# Remakes every output under hash seeds 0-4, two runs at a time, and compares each with results/t1642.
set -u
cd "$(dirname "$0")/.." || exit 1
run() {
    local seed=$1 dl=$2 out=$3/seed$1 phase phases="pairs control"
    [ -f results/t1642/score.json ] && phases="pairs control score"
    for phase in $phases; do
        env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1642.py "$phase" "$dl" --out "$out" >/dev/null
        echo "seed $seed $phase exit $?"
    done
}
export -f run
printf '%s\n' 0 1 2 3 4 | xargs -P 2 -I{} bash -c 'run "$@"' _ {} "$1" "$2"
failed=0
for seed in 0 1 2 3 4; do
    for f in pairs.json pairs.md control.json control.md score.json score.md; do
        [ -f results/t1642/$f ] || continue
        cmp results/t1642/$f "$2/seed$seed/$f" || failed=1
    done
    echo "seed $seed compared"
done
echo "differences: $failed"
exit $failed
