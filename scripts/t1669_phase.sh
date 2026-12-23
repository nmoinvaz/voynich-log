#!/bin/bash
# usage: t1669_phase.sh PHASE DL   (runs ZL3b and IT2a side by side)
set -u
cd "$(dirname "$0")/.." || exit 1
pids=()
for file in ZL3b IT2a; do
    nice -n 10 python3.14 -B -s scripts/t1669.py "$1" "$file" "$2" &
    pids+=($!)
done
failed=0
i=0
for file in ZL3b IT2a; do
    wait "${pids[$i]}"
    code=$?
    echo "$1 $file exit $code"
    [ $code -eq 0 ] || failed=1
    i=$((i + 1))
done
exit $failed
