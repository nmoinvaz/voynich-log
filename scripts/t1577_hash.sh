#!/bin/bash
# usage: t1577_hash.sh DL OUT ; seed 452 under hash seeds 0..4 (at most 4 at a time)
DL=$1; OUT=$2
cd "$(dirname "$0")/.." || exit 1
for h in 0 1 2 3; do
  mkdir -p "$OUT/h$h"
  PYTHONHASHSEED=$h nice -n 10 python3 -B -s scripts/t1577_score.py "$DL" "$OUT/h$h" 452 > "$OUT/h$h/log.txt" 2>&1 &
done
wait
mkdir -p "$OUT/h4"
PYTHONHASHSEED=4 nice -n 10 python3 -B -s scripts/t1577_score.py "$DL" "$OUT/h4" 452 > "$OUT/h4/log.txt" 2>&1
