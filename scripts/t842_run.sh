#!/bin/bash
# Usage: t842_run.sh fixture|power|gate|placebo|score [OUTDIR]
# T842_PY_FLAGS replaces -I -B, to run without isolated mode.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
nice -n 10 uv run -q --python python3.14 --with numpy python ${T842_PY_FLAGS--I -B} "$here/t842_clumps.py" \
  "$HOME/Source/voynich-log/dl/ivtff" "${2:-$here/../results/t842}" "$1"
