#!/bin/bash
# Usage: scripts/t760_run.sh gate|score [--mutate=class|expect|plant]
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0
dl=$HOME/Source/voynich-log/dl
nice -n 10 uv run -q --no-project --python "$HOME/.local/bin/python3.14" --with numpy \
    python -I -B scripts/t760_heads.py "$HOME/Source/voynich-research" "$dl/bible" scripts "$dl" "$@"
