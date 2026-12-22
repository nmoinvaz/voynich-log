#!/bin/bash
set -e
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONHASHSEED=0
PY="uv run --no-project --with numpy python -I -B"
IV=${IVTFF:-$HOME/Source/voynich-log/dl/ivtff}
case "$1" in
  gate) for c in "ZL3b A" "IT2a A" "ZL3b B" "IT2a B"; do $PY scripts/t910_par.py "$IV" results/t910 gate $c; done ;;
  placebo|score) $PY scripts/t910_par.py "$IV" results/t910 "$1" ;;
esac
