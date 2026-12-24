#!/bin/bash
# Usage: scripts/t1798_run.sh gate|manuscript SCRATCH
# Runs sections A and B side by side under PYTHONHASHSEED 0, then 1, and compares the outputs.
cd "$(dirname "$0")/.." || exit 1
step=$1
work=$2/h1
out=results/t1798
mkdir -p "$out" "$work"

status=0
for seed in 0 1; do
    dir=$out
    [ "$seed" -eq 1 ] && dir=$work
    pids=()
    for sec in A B; do
        nice -n 10 env PYTHONHASHSEED=$seed python3.14 -B -s scripts/t1798_run.py "$step" "$sec" \
            > "$dir/${step}_$sec.jsonl" 2> "$work/${step}_${sec}_$seed.err" &
        pids+=($!)
    done
    i=0
    for sec in A B; do
        wait "${pids[$i]}"
        code=$?
        echo "$step $sec hash seed $seed exit $code"
        [ "$code" -eq 0 ] || status=1
        i=$((i + 1))
    done
    [ "$status" -eq 0 ] || exit 1
done

for sec in A B; do
    cmp "$out/${step}_$sec.jsonl" "$work/${step}_$sec.jsonl"
    code=$?
    echo "cmp ${step}_$sec.jsonl exit $code"
    [ "$code" -eq 0 ] || status=1
done
exit $status
