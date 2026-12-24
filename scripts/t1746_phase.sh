#!/usr/bin/env bash
# One phase on both files, two processes. Usage: t1746_phase.sh PHASE DL [OUT] [HASHSEED]
set -u
cd "$(dirname "$0")/.." || exit 1
phase=$1
dl=$2
out=${3:-results/t1746}
seed=${4:-0}
pids=()
for file in IT2a GC2a; do
  env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1746.py "$phase" "$file" "$dl" --out "$out" &
  pids+=($!)
done
status=0
files=(IT2a GC2a)
for i in 0 1; do
  wait "${pids[$i]}"
  code=$?
  echo "$phase ${files[$i]} seed $seed exit $code"
  [ "$code" -eq 0 ] || status=1
done
exit "$status"
