#!/bin/bash
# usage: scripts/t1191_run.sh SCRATCH_DIR   (SCRATCH_DIR must be new or empty)
set -u
W="$(cd "$(dirname "$0")/.." && pwd)"
S="$1"
REPO="$HOME/Source/voynich-research"
OUT="$W/results/t1191/replay"
FROZEN="$S/frozen"
LOG="$W/results/t1191/run.log"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 BLIS_NUM_THREADS=1
mkdir -p "$OUT/current_map" "$FROZEN" "$S/mutant"
git -C "$W" archive c20baecf scripts results/t763 results/t792 tasks.csv findings.csv | tar -x -C "$FROZEN"
cp "$W"/scripts/t809_*.py "$FROZEN/scripts/"
: > "$LOG"

step() {
  name="$1"; shift
  start=$SECONDS
  "$@" >> "$LOG" 2>&1
  echo "step $name exit $? seconds $((SECONDS - start))" | tee -a "$LOG"
}
independent() { nice -n 10 python3.14 -I -B "$W/scripts/t809_independent.py" "$REPO" > "$OUT/independent.csv"; }
py() { nice -n 10 python3.14 -I -B "$@"; }

step independent independent
step audit py "$W/scripts/t809_audit.py" "$REPO" "$OUT" "$OUT/independent.csv"
step map_frozen py "$FROZEN/scripts/t809_map.py" "$OUT"
step mutate_barrier py "$W/scripts/t809_audit.py" "$REPO" "$S/mutant" "$OUT/independent.csv" --mutate=barrier
step mutate_gap py "$W/scripts/t809_independent.py" "$REPO" --mutate=gap
cp "$OUT/units.csv" "$OUT/current_map/units.csv"
step map_current py "$W/scripts/t809_map.py" "$OUT/current_map"
echo "all done" | tee -a "$LOG"
