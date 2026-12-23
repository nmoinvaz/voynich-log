#!/bin/bash
# usage: t1563_run.sh SCRIPT OUTDIR : hash seeds 0-4 and a repeat of seed 0
cd "$(dirname "$0")/.." || exit 1
for run in 0 1 2 3 4; do
  env PYTHONHASHSEED=$run nice -n 10 python3.14 -B -s "scripts/$1" "$2/hash$run.json" >/dev/null || exit 1
  echo "hash seed $run exit 0"
done
env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s "scripts/$1" "$2/hash0_again.json" >/dev/null || exit 1
cd "$2" || exit 1
cmp hash0.json hash0_again.json && echo "repeat identical"
for run in 1 2 3 4; do cmp hash0.json "hash$run.json" && echo "hash seed $run identical to 0"; done
