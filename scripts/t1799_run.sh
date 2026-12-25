#!/bin/bash
# Usage: scripts/t1799_run.sh gate|manuscript SCRATCH
# Runs sections A and B side by side. gate runs once under PYTHONHASHSEED 0; manuscript runs under
# PYTHONHASHSEED 0, then 1, and compares the outputs.
cd "$(dirname "$0")/.." || exit 1
step=$1
work=$2/h1
out=results/t1799
mkdir -p "$out" "$work"

seeds="0"
[ "$step" = manuscript ] && seeds="0 1"
status=0
for seed in $seeds; do
    dir=$out
    [ "$seed" -eq 1 ] && dir=$work
    pids=()
    for sec in A B; do
        if [ "$step" = gate ]; then
            cmd=(scripts/heldout_junction_forecast.py "$sec" swap)
        else
            cmd=(scripts/t1799_run.py manuscript "$sec")
        fi
        nice -n 10 env PYTHONHASHSEED=$seed python3.14 -B -s "${cmd[@]}" \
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

[ "$step" = manuscript ] || exit 0
for sec in A B; do
    cmp "$out/${step}_$sec.jsonl" "$work/${step}_$sec.jsonl"
    code=$?
    echo "cmp ${step}_$sec.jsonl exit $code"
    [ "$code" -eq 0 ] || status=1
done
exit $status
