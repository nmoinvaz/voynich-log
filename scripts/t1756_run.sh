#!/bin/sh
# Run one step; forecast, control and score run as two processes and are then merged.
# Usage: t1756_run.sh counts|calibrate|forecast|control|score DL OUT SCRATCH
set -eu
phase=$1 dl=$2 out=$3 scratch=$4
script=$(dirname "$0")/t1756_repeat.py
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
calibrate) run calibrate "$out" ;;
forecast | control) two "$phase" "$out" ;;
score) two score "$dl" "$out" ;;
*)
    echo "unknown step: $phase" >&2
    exit 2
    ;;
esac
