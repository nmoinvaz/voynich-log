#!/bin/sh
# t1004_run.sh OUT: replay T583 into OUT, run from the worktree root
OUT=$1
mkdir -p "$OUT"
B=$HOME/Source/voynich-log/dl
PYTHONHASHSEED=0 nice -n 10 perl -e 'alarm shift; exec @ARGV' 1800 python3 -P -s -B scripts/t1004_one_worker.py scripts/t583_interior_y_origin.py \
  "$HOME/Source/voynich-research" "$B/bible" "$PWD/scripts" "$B" "$OUT" "$B" > "$OUT/run.log" 2>&1
e=$?; echo "t583_interior_y_origin.py exit $e"; exit $e
