#!/bin/sh
# usage: t1055_run.sh WORKTREE
W=$1; OUT=$W/results/t1055/replay; D=$HOME/Source/voynich-log/dl; T=${TMPDIR:-/tmp}/t1055work
mkdir -p "$OUT/t503" "$T"
[ -e "$OUT/t467" ] || ln -s ../../t467 "$OUT/t467"
[ -e "$OUT/t498" ] || ln -s ../../t498 "$OUT/t498"
cd "$HOME/Source/voynich-research" || exit 1
py() { env -u PYTHONPATH PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B "$@"; }
note() { echo "$1 exit $2 $(date +%T)" >> "$OUT/done.txt"; }
: > "$OUT/done.txt"
note start 0
py "$W/scripts/t503_sheet_common.py" . "$D/bible" "$T" "$D" "$OUT/t503" > "$OUT/t503/t503.log" 2>&1; note sheet_common $?
py "$W/scripts/t503_quires.py" . "$D/bible" "$T" "$D" "$OUT/t503" > "$OUT/t503/quires.md" 2> "$OUT/quires.err"; note quires $?
py "$W/scripts/t503_graph.py" "$OUT" > "$OUT/graph_table.md" 2> "$OUT/graph.err"; note graph $?
