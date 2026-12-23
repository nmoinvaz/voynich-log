#!/bin/bash
# Replays T831 into results/t1193/replay. Usage: scripts/t1193_run.sh (from the repo root)
set -u
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
REPO=~/Source/voynich-research
DL=~/Source/voynich-log/dl
OUT=results/t1193/replay
mkdir -p "$OUT/logs"
run() {
  log=$1; shift
  s=$(date +%s)
  nice -n 10 timeout 3000 uv run -q --no-project --with numpy python -I -B "$@" > "$OUT/logs/$log.log"
  code=$?
  echo "$log exit $code $(($(date +%s) - s))s" >> "$OUT/logs/exit.txt"
  [ $code -eq 0 ] || exit $code
}
q() { run "$1" scripts/t831_squares.py "$REPO" "$DL" "$OUT" "${@:2}"; }
q reader reader
q gates gates
for k in 0 1 2; do q controls$k controls $k/3; done
q merge merge
q score score
run graph scripts/t1193_t831_graph.py
