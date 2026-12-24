#!/bin/bash
# usage: t1601_repeat.sh DL RESEARCH SCRATCH
# Remakes every output under hash seeds 0-4, two runs at a time, and compares each with results/t1601.
set -u
cd "$(dirname "$0")/.." || exit 1
run() {
    local seed=$1 dl=$2 research=$3 out=$4/seed$1 phase
    for phase in texts pairs control score; do
        env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1601_run.py "$phase" "$dl" "$research" --out "$out"
        echo "seed $seed $phase exit $?"
    done
}
export -f run
printf '%s\n' 0 1 2 3 4 | xargs -P 2 -I{} bash -c 'run "$@"' _ {} "$1" "$2" "$3"
failed=0
for seed in 0 1 2 3 4; do
    for f in texts pairs control score; do
        cmp "results/t1601/$f.json" "$3/seed$seed/$f.json" || failed=1
        cmp "results/t1601/$f.md" "$3/seed$seed/$f.md" || failed=1
    done
    echo "seed $seed compared"
done
echo "differences: $failed"
exit $failed
