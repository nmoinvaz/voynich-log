#!/bin/bash
# usage: t1686_repeat.sh DL SCRATCH
# Remakes every output under hash seeds 0-4, two runs at a time, and compares each with results/t1686.
set -u
cd "$(dirname "$0")/.." || exit 1
run() {
    local seed=${1%:*} file=${1#*:} dl=$2 out=$3/seed${1%:*} phase
    local phases="sizes forecast control score"
    [ "$file" = GC2a ] && phases="sizes forecast"  # GC2a failed its forecast
    for phase in $phases; do
        env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1686.py "$phase" "$file" "$dl" --out "$out"
        echo "seed $seed $file $phase exit $?"
    done
}
export -f run
for file in IT2a GC2a; do
    printf '%s\n' 0:$file 1:$file 2:$file 3:$file 4:$file | xargs -P 2 -I{} bash -c 'run "$@"' _ {} "$1" "$2"
done
failed=0
for seed in 0 1 2 3 4; do
    for file in IT2a GC2a; do
        kinds="sizes forecast control null_arm score"
        [ $file = GC2a ] && kinds="sizes forecast"
        for kind in $kinds; do
            cmp "results/t1686/${kind}_$file.json" "$2/seed$seed/${kind}_$file.json" || failed=1
        done
    done
    echo "seed $seed compared"
done
echo "differences: $failed"
exit $failed
