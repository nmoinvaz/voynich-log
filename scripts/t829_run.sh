#!/bin/bash
# Usage: t829_run.sh fixture|gate|placebo|score|after [OUTDIR]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
if [ "$1" = after ]; then script=t829_after.py mode=; else script=t829_junction.py mode=$1; fi
nice -n 10 uv run -q --python python3.14 --with numpy python -I -B "$here/$script" \
  "$HOME/Source/voynich-log/dl/ivtff" "${2:-$here/../results/t829}" $mode
