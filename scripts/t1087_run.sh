#!/bin/bash
# Usage: t1087_run.sh SCRATCH
set -u
S=$1
W=$(cd "$(dirname "$0")/.." && pwd)
L=$HOME/Source/voynich-log/dl
O=$W/results/t1087/replay
mkdir -p "$O" "$S/work"
cd "$HOME/Source/voynich-research" || exit 1

step() {
  local name=$1 start=$SECONDS rc; shift
  "$@" > "$S/$name.out" 2> "$S/$name.err"; rc=$?
  echo "$name exit $rc, $((SECONDS - start)) s" >> "$O/exits.txt"
  return $rc
}

t590() {
  PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B "$W/scripts/t590_section_leaves.py" . "$L/bible" "$S/work" "$L" "$O" "$L" "$1"
}

: > "$O/exits.txt"
step pages t590 pages && step controls t590 controls && step grid t590 grid && step verdict t590 verdict &&
  step report nice -n 10 python3.14 -I -B "$W/scripts/t590_report.py" "$O"
rc=$?
cat "$S/controls.out" "$S/grid.out" "$S/verdict.out" > "$O/run.log"
echo "all exit $rc" >> "$O/exits.txt"
