#!/bin/bash
# Usage: t817_run.sh fixture|gate|score [OUTDIR]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
nice -n 10 uv run -q --python python3.14 --with numpy python -I -B "$here/t817_spaces.py" \
  "$HOME/Source/voynich-log/dl/ivtff" "${2:-$here/../results/t817}" "$1"
