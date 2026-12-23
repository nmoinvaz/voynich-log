#!/bin/bash
# runs every T778 phase through the patched copy, with exit codes and seconds in results/t1183/run.log
W=$(cd "$(dirname "$0")/.." && pwd)
RUN=$W/scripts/t1183_t778_run.sh
OUT=$W/results/t1183/replay
LOG=$W/results/t1183/run.log
mkdir -p "$OUT"

step() {
  local tag="$1${2:+_$2}${3:+_$3}" start=$SECONDS
  "$RUN" "$@"
  echo "$tag $(awk 'END {print "exit", $3}' "$OUT/done.$tag.txt") $((SECONDS - start)) s" >> "$LOG"
}

step fixture
for m in lowgate nostrat nolen noleave dflip gateb swapplant adjacent; do step fixture "--mutate=$m"; done
step count
for phase in gate score beside; do
  step "$phase" ZL3b & step "$phase" IT2a & wait
done
step report
start=$SECONDS
nice -n 10 ~/.local/bin/python3.14 -I -B "$W/scripts/t1183_graph.py" > "$W/results/t1183/graph.log" 2>&1
echo "graph exit $? $((SECONDS - start)) s" >> "$LOG"
