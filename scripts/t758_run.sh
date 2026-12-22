#!/bin/bash
# Usage: scripts/t758_run.sh reproduce|gate|score [--mutate=order|edge|seed]
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0
repo=$HOME/Source/voynich-research
dl=$HOME/Source/voynich-log/dl

run() {
    local script=$1
    shift
    nice -n 10 uv run -q --no-project --python "$HOME/.local/bin/python3.14" --with numpy \
        python -I -B "scripts/$script" "$repo" "$dl/bible" scripts "$dl" "$@"
}

mode=$1
shift
if [ "$mode" = reproduce ]; then
    run t756_section.py gate | diff results/t756/gate.md -
    run t756_section.py score | diff results/t756/tables.md -
    echo "T756 gate.md and tables.md reproduced byte for byte"
else
    run t758_odds.py "$mode" "$@"
fi
