#!/bin/sh
# Run one step; forecast and score run as two processes and are then merged.
# Usage: t1736_run.sh counts|forecast|control|score DL OUT SCRATCH
set -eu
phase=$1 dl=$2 out=$3 scratch=$4
here=$(dirname "$0")
script=$here/t1736.py
mkdir -p "$scratch"
case $phase in
counts | control)
    nice -n 10 python3.14 -B -s "$script" "$phase" "$dl" "$out"
    ;;
forecast | score)
    nice -n 10 python3.14 -B -s "$script" "$phase" "$dl" "$out" 0 "$scratch" &
    first=$!
    nice -n 10 python3.14 -B -s "$script" "$phase" "$dl" "$out" 1 "$scratch" &
    second=$!
    wait "$first"
    wait "$second"
    python3.14 -B -s "$script" merge "$phase" "$out" "$scratch"
    ;;
*)
    echo "unknown step: $phase" >&2
    exit 2
    ;;
esac
