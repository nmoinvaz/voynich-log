#!/bin/bash
# T1097: run the sed-patched copy of T686's script. Usage: t1097_run.sh SCRATCH gate|score
# SCRATCH/dl links ~/Source/voynich-log/dl and holds timm_gen's Glyph.java.
W=$(cd "$(dirname "$0")/.." && pwd)
S=$1
cd "$HOME/Source/voynich-research" || exit 1
{
  OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 nice -n 10 \
    uv run -q --no-project --python python3.14 --with numpy python -I -B \
    "$W/scripts/t1097_run_t686.py" . "$HOME/Source/voynich-log/dl/bible" "$S/work" "$S/dl" "$2"
  echo "exit $?"
} > "$W/results/t1097/replay/$2.log" 2>&1
tail -1 "$W/results/t1097/replay/$2.log"
