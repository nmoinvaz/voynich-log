#!/bin/bash
# usage: t1629_measure.sh DL [OUT]
# Measures the 200 tables of both variants, the two side by side.
set -u
cd "$(dirname "$0")/.." || exit 1
out=${2:-results/t1629}
pids=()
for variant in reset flow; do
    env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1629.py measure "$1" "$variant" --out "$out" &
    pids+=($!)
done
failed=0
i=0
for variant in reset flow; do
    wait "${pids[$i]}"
    code=$?
    echo "$variant exit $code"
    [ "$code" -eq 0 ] || failed=1
    i=$((i + 1))
done
exit $failed
