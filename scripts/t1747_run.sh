#!/bin/sh
# Run one step; forecast runs as two processes and is then merged.
# Usage: t1747_run.sh counts|forecast|control|score DL OUT SCRATCH
set -eu
phase=$1 dl=$2 out=$3 scratch=$4
script=$(dirname "$0")/t1747.py
mkdir -p "$scratch" "$out"
case $phase in
counts | score)
    nice -n 10 python3.14 -B -s "$script" "$phase" "$dl" "$out"
    ;;
control)
    nice -n 10 python3.14 -B -s "$script" control "$out"
    ;;
forecast)
    nice -n 10 python3.14 -B -s "$script" forecast "$out" 0 "$scratch" &
    first=$!
    nice -n 10 python3.14 -B -s "$script" forecast "$out" 1 "$scratch" &
    second=$!
    wait "$first"
    wait "$second"
    python3.14 -B -s "$script" merge "$out" "$scratch"
    ;;
*)
    echo "unknown step: $phase" >&2
    exit 2
    ;;
esac
