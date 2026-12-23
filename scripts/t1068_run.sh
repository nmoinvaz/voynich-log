#!/bin/sh
# usage: t1068_run.sh WORKTREE
W=$1; OUT=$W/results/t1068/replay; D=$HOME/Source/voynich-log/dl; T=${TMPDIR:-/tmp}/t1068work
mkdir -p "$OUT/t507" "$T"
[ -e "$OUT/t503" ] || ln -s ../../t503 "$OUT/t503"
cd "$HOME/Source/voynich-research" || exit 1
py() { env -u PYTHONPATH PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B "$@"; }
note() { echo "$1 exit $2 $(date +%T)" >> "$OUT/done.txt"; }
: > "$OUT/done.txt"
note start 0
py "$W/scripts/t1068_run.py" "$W/scripts/t507_coined.py" . "$D/bible" "$T" "$D" "$OUT/t507" > "$OUT/t507/t507.log" 2>&1; note coined $?
py "$W/scripts/t507_graph.py" "$OUT" > "$OUT/graph_table.md" 2> "$OUT/graph.err"; note graph $?
