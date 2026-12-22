#!/bin/bash
# Run one step: t820_run.sh SCRIPT ARGS...   (the four path arguments the findings' scripts need are added)
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
export PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
dl="$HOME/w423/dl"
cd "$HOME/v/vr"
exec nice -n 10 uv run -q --no-project --with numpy python -P -s -B "$here/scripts/$1" . "$dl/bible" "$here/scripts" "$dl" "$here/results/t820" "$dl" "${@:2}"
