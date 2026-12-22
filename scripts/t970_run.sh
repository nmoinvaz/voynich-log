#!/bin/sh
# t970_run.sh OUT: replay T535 into OUT/t535, run from the worktree root
OUT=$1/t535
mkdir -p "$OUT"
for t in t509 t530 t531; do [ -e "$1/$t" ] || ln -s "$PWD/results/$t" "$1/$t"; done
set -- "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" "$PWD/scripts" "$HOME/Source/voynich-log/dl" "$OUT"
PYTHONHASHSEED=0 nice -n 10 perl -e 'alarm shift; exec @ARGV' 3600 python3 -P -s -B scripts/t970_one_worker.py scripts/t535_combined_edge.py "$@" "$HOME/Source/voynich-log/dl" > "$OUT/run.log" 2>&1
e=$?; echo "t535_combined_edge.py exit $e"; [ $e -eq 0 ] || exit $e
PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B scripts/t535_report.py "$@" > "$OUT/report.log" 2>&1
e=$?; echo "t535_report.py exit $e"; exit $e
