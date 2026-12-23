#!/bin/bash
# usage: t1607_repeat.sh DL SCRATCH
# Remakes every output under hash seeds 0-4, two runs at a time, and compares each with results/t1607.
set -u
cd "$(dirname "$0")/.." || exit 1
run() {
    local seed=$1 dl=$2 out=$3/seed$1 phase
    for phase in pairs control score; do
        env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1607.py "$phase" "$dl" --out "$out"
        echo "seed $seed $phase exit $?"
    done
}
export -f run
printf '%s\n' 0 1 2 3 4 | xargs -P 2 -I{} bash -c 'run "$@"' _ {} "$1" "$2"
failed=0
for seed in 0 1 2 3 4; do
    for f in pairs.json pairs.md control.json control.md score.json score.md; do
        cmp results/t1607/$f "$2/seed$seed/$f" || failed=1
    done
    echo "seed $seed compared"
done
echo "differences: $failed"
exit $failed
