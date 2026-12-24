#!/bin/sh
# Run one step; size, forecast and power run as two processes and are then merged.
# Usage: t1759_run.sh counts|size|forecast|control|score|power DL OUT SCRATCH
set -eu
phase=$1 dl=$2 out=$3 scratch=$4
script=$(dirname "$0")/t1759_lag.py
mkdir -p "$scratch" "$out"
run() {
    nice -n 10 python3.14 -B -s "$script" "$@"
}
two() {
    run "$@" 0 "$scratch" &
    first=$!
    run "$@" 1 "$scratch" &
    second=$!
    wait "$first"
    wait "$second"
    run merge "$phase" "$out" "$scratch"
}
case $phase in
counts) run counts "$dl" "$out" ;;
size | power) two "$phase" "$dl" "$out" ;;
forecast) two forecast "$out" ;;
control) run control "$out" ;;
score) run score "$dl" "$out" ;;
*)
    echo "unknown step: $phase" >&2
    exit 2
    ;;
esac
