#!/bin/bash
# usage: t1577_rev_hash.sh DL OUTROOT ; phase-2 base and seed 452 under PYTHONHASHSEED 0,2,3,4 (4 processes)
DL=$1; OUT=$2
cd "$(dirname "$0")/.." || exit 1
for h in 0 2 3 4; do
  mkdir -p "$OUT/rev_h$h"
  ( PYTHONHASHSEED=$h nice -n 10 python3 -B -s scripts/t1577_rev.py "$DL" "$OUT/rev_h$h" 0 > /dev/null 2>&1
    PYTHONHASHSEED=$h nice -n 10 python3 -B -s scripts/t1577_rev.py "$DL" "$OUT/rev_h$h" 452 > /dev/null 2>&1 ) &
done
wait
