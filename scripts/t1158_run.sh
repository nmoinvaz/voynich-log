#!/bin/bash
# Usage: t1158_run.sh SCRATCH, from anywhere. Replays T596 into results/t1158/replay/.
set -u
S=$1
W=$(cd "$(dirname "$0")/.." && pwd)
L=$HOME/Source/voynich-log/dl
O=$W/results/t1158/replay
mkdir -p "$O" "$S/work"
cd "$HOME/Source/voynich-research" || exit 1

step() {
  local name=$1 start=$SECONDS rc; shift
  "$@" > "$O/$name.out" 2> "$S/$name.err"; rc=$?
  echo "$name exit $rc, $((SECONDS - start)) s" >> "$O/exits.txt"
  return $rc
}

t596() {
  PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B "$W/scripts/t596_cut_coupling.py" . "$L/bible" "$S/work" "$L" "$O" "$L" "$1"
}

: > "$O/exits.txt"
step controls t596 controls && step explain t596 explain &&
  step plot nice -n 10 python3.14 -I -B "$W/scripts/t596_plot.py" "$O"
rc=$?
echo "all exit $rc" >> "$O/exits.txt"
