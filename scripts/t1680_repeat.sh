#!/bin/bash
# usage: t1680_repeat.sh DL SCRATCH
# Remakes every output under PYTHONHASHSEED=1, the two orders side by side, and compares.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1 new=$2
order_run() { # label, output folder, extra flag
    local failed=0 phase file
    for phase in cells forecast control scores result; do
        for file in IT2a ZL3b; do
            env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/t1680.py "$phase" "$file" "$dl" $3 --out "$2"
            local code=$?
            echo "$1 $phase $file exit $code"
            [ $code -eq 0 ] || failed=1
        done
    done
    return $failed
}
order_run named "$new" "" &
first=$!
order_run count "$new/count_order" --count-order &
second=$!
failed=0
wait "$first" || failed=1
wait "$second" || failed=1
env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/t1680_premise.py "$dl" >"$new/premise.json" || failed=1
compared=0
while IFS= read -r file; do
    cmp "results/t1680/$file" "$new/$file" || failed=1
    compared=$((compared + 1))
done < <(cd results/t1680 && ls ./*.json count_order/*.json)
echo "files compared: $compared"
echo "differences or failures: $failed"
exit $failed
