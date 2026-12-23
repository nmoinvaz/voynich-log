#!/bin/bash
# usage: t1654_spread.sh DL OUT SCRATCH   (run from the repository root)
DL=$1
OUT=$2
S=$3
rc=0
for h in 0 2 3 4; do
  d="$S/h$h"
  mkdir -p "$d"
  cp "$OUT/zl3b_z.csv" "$OUT/forecast_copies.csv" "$OUT/forecast.txt" "$OUT/control.txt" "$d/"
  PYTHONHASHSEED=$h python3 -B -s scripts/t1654_run.py score "$DL" "$d" > "$d/score.log" 2>&1
  echo "score PYTHONHASHSEED=$h exit $?"
  for f in score.csv score_splits.csv score_variants.csv score_it2a.csv score_baseline.csv verdict.txt; do
    if cmp "$OUT/$f" "$d/$f"; then echo "identical $f"; else echo "DIFFERENT $f"; rc=1; fi
  done
done
exit $rc
