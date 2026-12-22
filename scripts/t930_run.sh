#!/bin/bash
# Usage: t930_run.sh fixture|natural|gate|score [OUTDIR]
# T930_PY_FLAGS replaces -I -B, to run without isolated mode.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
nice -n 10 uv run -q --python python3.14 --with numpy python ${T930_PY_FLAGS--I -B} \
  "$here/t930_forms.py" "$HOME/Source/voynich-log/dl" "${2:-$here/../results/t930}" "$1"
