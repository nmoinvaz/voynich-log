#!/bin/sh
# usage: t1070_prefix.sh WORKTREE  (the first failed run and its diagnosis, on the whole scripts/ tree of b8495298)
W=$1; OUT=$W/results/t1070/replay; D=$HOME/Source/voynich-log/dl; T=${TMPDIR:-/tmp}/t1070work
mkdir -p "$OUT/prefix/t514" "$T"
P=$(mktemp -d "$T/b8495298.XXXXXX") || exit 1
[ -e "$OUT/prefix/t503" ] || ln -s ../../../t503 "$OUT/prefix/t503"
git -C "$W" archive b8495298 scripts | tar -x -C "$P" || exit 1
cd "$HOME/Source/voynich-research" || exit 1
py() { env -u PYTHONPATH PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B "$@"; }
note() { echo "$1 exit $2 $(date +%T)" >> "$OUT/../exits.txt"; }
py "$P/scripts/t514_pen_slips.py" . "$D/bible" "$T" "$D" "$OUT/prefix/t514" > "$OUT/prefix/t514/failed_run.log" 2>&1; note prefix_pen_slips $?
py "$P/scripts/t514_diag.py" . "$D/bible" "$T" "$D" "$OUT/prefix/t514" > "$OUT/prefix/t514/diag.txt" 2>&1; note prefix_diag $?
