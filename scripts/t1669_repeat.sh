#!/bin/bash
# usage: t1669_repeat.sh DL SCRATCH
# Remakes every output under hash seeds 0-4, two runs at a time, and compares each with results/t1669.
set -u
cd "$(dirname "$0")/.." || exit 1
run() {
    local seed=${1%:*} file=${1#*:} dl=$2 out=$3/seed${1%:*} phase
    for phase in cells forecast control score; do
        env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1669.py "$phase" "$file" "$dl" --out "$out"
        echo "seed $seed $file $phase exit $?"
    done
}
export -f run
# ZL3b first: IT2a's score reads ZL3b's control
for file in ZL3b IT2a; do
    printf '%s\n' 0:$file 1:$file 2:$file 3:$file 4:$file | xargs -P 2 -I{} bash -c 'run "$@"' _ {} "$1" "$2"
done
failed=0
for seed in 0 1 2 3 4; do
    for file in ZL3b IT2a; do
        for name in cells forecast calibration control score; do
            cmp "results/t1669/${name}_$file.json" "$2/seed$seed/${name}_$file.json" || failed=1
        done
    done
    echo "seed $seed compared"
done
echo "differences: $failed"
exit $failed
