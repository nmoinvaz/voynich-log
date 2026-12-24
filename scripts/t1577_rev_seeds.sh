#!/bin/bash
# usage: t1577_rev_seeds.sh DL OUT ; phase-2 seeds 452..463 (3 processes after the base job)
DL=$1; OUT=$2
cd "$(dirname "$0")/.." || exit 1
nice -n 10 python3 -I -B scripts/t1577_rev.py "$DL" "$OUT" 0 > "$OUT/log_base.txt" 2>&1 &
for g in "452 453 454 455" "456 457 458 459" "460 461 462 463"; do
  nice -n 10 python3 -I -B scripts/t1577_rev.py "$DL" "$OUT" $g > "$OUT/log_${g// /_}.txt" 2>&1 &
done
wait
