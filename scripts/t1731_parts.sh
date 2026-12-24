#!/bin/sh
# Run one phase (forecast or score) as two processes, then merge the parts.
# Usage: t1731_parts.sh PHASE DL OUT SCRATCH
set -eu
phase=$1 dl=$2 out=$3 scratch=$4
here=$(dirname "$0")
mkdir -p "$scratch"
nice -n 10 python3.14 -B -s "$here/t1731.py" "$phase" "$dl" "$out" 0 "$scratch" &
first=$!
nice -n 10 python3.14 -B -s "$here/t1731.py" "$phase" "$dl" "$out" 1 "$scratch" &
second=$!
wait "$first"
wait "$second"
python3.14 -B -s "$here/t1731.py" merge "$phase" "$out" "$scratch"
