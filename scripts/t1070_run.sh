#!/bin/sh
# usage: t1070_run.sh WORKTREE
W=$1; OUT=$W/results/t1070/replay; D=$HOME/Source/voynich-log/dl; T=${TMPDIR:-/tmp}/t1070work
mkdir -p "$OUT/t514" "$OUT/prefix/t514" "$T/prefix"
[ -e "$OUT/t503" ] || ln -s ../../t503 "$OUT/t503"
[ -e "$OUT/prefix/t503" ] || ln -s ../../../t503 "$OUT/prefix/t503"
git -C "$W" show b8495298:scripts/t514_pen_slips.py > "$T/prefix/t514_pen_slips.py" || exit 1
git -C "$W" show b8495298:scripts/t514_diag.py > "$T/prefix/t514_diag.py" || exit 1
cd "$HOME/Source/voynich-research" || exit 1
py() { env -u PYTHONPATH PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B "$@"; }
old() { env PYTHONPATH="$W/scripts" PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B "$@"; }
note() { echo "$1 exit $2 $(date +%T)" >> "$OUT/../exits.txt"; }
: > "$OUT/../exits.txt"
note start 0
py "$W/scripts/t514_pen_slips.py" . "$D/bible" "$T" "$D" "$OUT/t514" > "$OUT/t514/t514.log" 2>&1; note pen_slips $?
py "$W/scripts/t514_beyond.py" . "$D/bible" "$T" "$D" "$OUT/t514" > "$OUT/beyond.log" 2>&1; note beyond $?
py "$W/scripts/t514_graph.py" "$OUT" > "$OUT/graph_table.md" 2> "$OUT/graph.err"; note graph $?
py "$W/scripts/t514_diag.py" . "$D/bible" "$T" "$D" "$OUT/t514" > "$OUT/diag_current.txt" 2>&1; note diag_current $?
old "$T/prefix/t514_pen_slips.py" . "$D/bible" "$T" "$D" "$OUT/prefix/t514" > "$OUT/prefix/t514/failed_run.log" 2>&1; note prefix_pen_slips $?
old "$T/prefix/t514_diag.py" . "$D/bible" "$T" "$D" "$OUT/prefix/t514" > "$OUT/prefix/t514/diag.txt" 2>&1; note prefix_diag $?
