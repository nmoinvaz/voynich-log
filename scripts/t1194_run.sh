#!/bin/bash
# Usage: t1194_run.sh STEP... (fixture gate placebo score chance graph)
here=$(cd "$(dirname "$0")" && pwd)
out=$here/../results/t1194/replay
ivtff=$HOME/Source/voynich-log/dl/ivtff
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p "$out"
py=(nice -n 10 uv run -q --no-project --python python3.14 --with numpy python -I -B)
for step in "$@"; do
  case $step in
    chance) "${py[@]}" "$here/t1194_run.py" chance "$ivtff" "$out" ;;
    graph) "${py[@]}" "$here/t1194_graph.py" ;;
    *) "${py[@]}" "$here/t1194_run.py" clumps "$ivtff" "$out" "$step" ;;
  esac > "$out/$step.log" 2>&1
  code=$?
  echo "$step exit $code" | tee -a "$out/exits.txt"
done
