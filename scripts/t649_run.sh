#!/bin/bash
# Run one step: t649_run.sh SCRIPT ARGS...
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
export PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
dl="$HOME/Source/voynich-log/dl"
cd "$HOME/Source/voynich-research"
exec nice -n 10 uv run -q --no-project --with numpy python -P -s -B "$here/scripts/$1" . "$dl/bible" "$here/scripts" "$dl" "$here/results/t649" "$dl" "${@:2}"
