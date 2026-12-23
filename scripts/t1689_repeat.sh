#!/bin/bash
# usage: t1689_repeat.sh DL SCRATCH
# Remakes every committed output under hash seeds 0-4, two runs at a time, and compares each.
set -u
cd "$(dirname "$0")/.." || exit 1
run() {
    local seed=${1%:*} file=${1#*:} dl=$2 out=$3/seed${1%:*} phase
    for phase in cells forecast control pages score; do
        [ -f "results/t1689/${phase}_$file.json" ] || continue
        env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1689.py "$phase" "$file" "$dl" --out "$out"
        echo "seed $seed $file $phase exit $?"
    done
}
export -f run
# IT2a first: GC2a's later phases read IT2a's control
for file in IT2a GC2a; do
    printf '%s\n' 0:$file 1:$file 2:$file 3:$file 4:$file | xargs -P 2 -I{} bash -c 'run "$@"' _ {} "$1" "$2"
done
failed=0
for seed in 0 1 2 3 4; do
    count=0
    for path in results/t1689/{cells,forecast,control,pages,score}_*.json; do
        [ -f "$path" ] || continue
        cmp "$path" "$2/seed$seed/$(basename "$path")" || failed=1
        count=$((count + 1))
    done
    echo "seed $seed compared $count files"
done
echo "differences: $failed"
exit $failed
