#!/bin/sh
# t1202_run.sh OUT: replay T571 into OUT, run from the worktree root
OUT=$PWD/$1
mkdir -p "$OUT"
B=$HOME/Source/voynich-log/dl
export PYTHONHASHSEED=0

nice -n 10 python3.14 -P -s -B scripts/t571_y_to_q.py "$HOME/Source/voynich-research" "$B/bible" "$PWD/scripts" "$B" "$OUT" "$B" > "$OUT/run.log" 2>&1
e=$?; echo "t571_y_to_q.py exit $e"; [ $e -eq 0 ] || exit $e

nice -n 10 python3.14 -P -s -B scripts/t571_report.py "$OUT" "$HOME/Source/voynich-research" "$B/bible" "$B" > "$OUT/report.log" 2>&1
e=$?; echo "t571_report.py exit $e"; exit $e
