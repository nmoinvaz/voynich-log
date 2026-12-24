#!/bin/sh
# Run one step; size and forecast run as two processes and are then merged.
# Usage: t1764_run.sh counts|size|forecast|bisect|control|score DL OUT SCRATCH
set -eu
phase=$1 dl=$2 out=$3 scratch=$4
script=$(dirname "$0")/t1764_carry.py
mkdir -p "$scratch" "$out"
run() {
    nice -n 10 python3.14 -B -s "$script" "$@"
}
case $phase in
size | forecast)
    run "$phase" "$dl" "$out" 0 "$scratch" &
    first=$!
    run "$phase" "$dl" "$out" 1 "$scratch" &
    second=$!
    wait "$first"
    wait "$second"
    run merge "$phase" "$out" "$scratch"
    ;;
counts | bisect | control | score) run "$phase" "$dl" "$out" ;;
*)
    echo "unknown step: $phase" >&2
    exit 2
    ;;
esac
