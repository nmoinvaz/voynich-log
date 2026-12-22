#!/bin/bash
set -e
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONHASHSEED=0
PY="uv run --no-project --with numpy python -I -B"
DL=${DL:-$HOME/Source/voynich-log/dl}
case "$1" in
  gate) $PY scripts/t977_par.py "$DL/ivtff" "$DL" results/t977 gate "$2" ;;
  checks|score) $PY scripts/t977_par.py "$DL/ivtff" "$DL" results/t977 "$1" ;;
esac
