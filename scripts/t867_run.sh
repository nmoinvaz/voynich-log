#!/bin/bash
# Usage: t867_run.sh fixture|power|gate|score [OUTDIR]
# T867_PY_FLAGS replaces -I -B, to run without isolated mode.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
nice -n 10 uv run -q --python python3.14 --with numpy python ${T867_PY_FLAGS--I -B} "$here/t867_squeeze.py" \
  "$HOME/Source/voynich-log/dl/ivtff" "${2:-$here/../results/t867}" "$1"
