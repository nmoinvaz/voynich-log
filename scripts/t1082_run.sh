#!/bin/sh
# t1082_run.sh WORK: replay T551 into results/t1082/replay, run from the worktree root
W=$1
B=$PWD/results/t1082/replay
OUT=$B/t551
mkdir -p "$OUT"
for t in t533 t545; do [ -e "$B/$t" ] || ln -s "$PWD/results/$t" "$B/$t"; done
export PYTHONHASHSEED=0 OMP_NUM_THREADS=1
py() { nice -n 10 python3.14 -P -s -B "$@"; }
set -- "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" "$W" "$HOME/Source/voynich-log/dl" "$OUT" \
    "$HOME/Source/voynich-log/dl"
py scripts/t551_a_same_deck.py "$@" > "$OUT/t551.log" 2>&1
e=$?; echo "t551_a_same_deck.py exit $e"; [ $e -eq 0 ] || exit $e
py scripts/t551_report.py "$@" > "$W/report.log" 2>&1
e=$?; echo "t551_report.py exit $e"; [ $e -eq 0 ] || exit $e
py scripts/t551_graph.py "$B" > "$W/graph.log" 2>&1
e=$?; echo "t551_graph.py exit $e"; exit $e
