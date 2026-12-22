#!/bin/bash
# Usage: t854_run.sh fixture|power|gate|placebo|score [OUTDIR]
# T854_PY_FLAGS replaces -I -B, to run without isolated mode.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
nice -n 10 uv run -q --python python3.14 --with numpy python ${T854_PY_FLAGS--I -B} "$here/t854_carry.py" \
  "$HOME/Source/voynich-log/dl/ivtff" "${2:-$here/../results/t854}" "$1"
