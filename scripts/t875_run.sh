#!/bin/bash
# Usage: t875_run.sh fixture|gate|score|scale [OUTDIR]
# T875_PY_FLAGS replaces -I -B, to run without isolated mode.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
run() { nice -n 10 uv run -q --python python3.14 --with numpy python ${T875_PY_FLAGS--I -B} "$@"; }
ivtff=$HOME/Source/voynich-log/dl/ivtff out=${2:-$here/../results/t875}
case $1 in
  scale) run "$here/t875_scale.py" "$ivtff" "$out" ;;
  *) run "$here/t875_head.py" "$ivtff" "$out" "$1" ;;
esac
