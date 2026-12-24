#!/bin/bash
# usage: t1577_run.sh DL OUT  (12 seeds in 4 processes)
DL=$1; OUT=$2
cd "$(dirname "$0")/.." || exit 1
for g in "452 453 454" "455 456 457" "458 459 460" "461 462 463"; do
  nice -n 10 python3 -I -B scripts/t1577_score.py "$DL" "$OUT" $g > "$OUT/log_${g// /_}.txt" 2>&1 &
done
wait
