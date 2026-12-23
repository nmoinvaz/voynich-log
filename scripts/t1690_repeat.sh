#!/bin/bash
# usage: t1690_repeat.sh DL SCRATCH
# Remakes every output under hash seeds 0-4, two runs at a time, and compares each with results/t1690.
set -u
cd "$(dirname "$0")/.." || exit 1
run() {
    local seed=${1%:*} file=${1#*:} dl=$2 out=$3/seed${1%:*} phase
    for phase in cells forecast control score; do
        env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1690.py "$phase" "$file" "$dl" --out "$out"
        echo "seed $seed $file $phase exit $?"
    done
}
export -f run
# IT2a first: GC2a's control and score read IT2a's gates
for file in IT2a GC2a; do
    printf '%s\n' 0:$file 1:$file 2:$file 3:$file 4:$file | xargs -P 2 -I{} bash -c 'run "$@"' _ {} "$1" "$2"
done
failed=0
for seed in 0 1 2 3 4; do
    for file in IT2a GC2a; do
        for kind in cells forecast control null_arm both_arm score; do
            cmp "results/t1690/${kind}_$file.json" "$2/seed$seed/${kind}_$file.json" || failed=1
        done
    done
    echo "seed $seed compared"
done
echo "differences: $failed"
exit $failed
