#!/bin/bash
# usage: t1674_repeat.sh DL SCRATCH
# Remakes every output under hash seeds 0-4, two runs at a time, and compares each with results/t1674.
set -u
cd "$(dirname "$0")/.." || exit 1
phases="cells pairs forecast control pages score"
run() {
    local seed=${1%:*} file=${1#*:} dl=$2 out=$3/seed${1%:*} phase
    for phase in $4; do
        env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1674.py "$phase" "$file" "$dl" --out "$out"
        echo "seed $seed $file $phase exit $?"
    done
}
export -f run
# IT2a first: ZL3b's later phases read IT2a's control
for file in IT2a ZL3b; do
    printf '%s\n' 0:$file 1:$file 2:$file 3:$file 4:$file | xargs -P 2 -I{} bash -c 'run "$@"' _ {} "$1" "$2" "$phases"
done
failed=0
for seed in 0 1 2 3 4; do
    for file in IT2a ZL3b; do
        for phase in $phases; do
            cmp "results/t1674/${phase}_$file.json" "$2/seed$seed/${phase}_$file.json" || failed=1
        done
    done
    echo "seed $seed compared"
done
echo "differences: $failed"
exit $failed
