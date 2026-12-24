#!/usr/bin/env bash
# The planned shift search, then the add-one-half forecast. Usage: t1746_after.sh DL [OUT] [HASHSEED]
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1
out=${2:-results/t1746}
seed=${3:-0}
status=0
bash scripts/t1746_phase.sh search "$dl" "$out" "$seed" || status=1
pids=()
for file in IT2a GC2a; do
  env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1746_half.py "$file" "$dl" --out "$out" &
  pids+=($!)
done
for pid in "${pids[@]}"; do
  wait "$pid"
  code=$?
  echo "half seed $seed exit $code"
  [ "$code" -eq 0 ] || status=1
done
exit "$status"
