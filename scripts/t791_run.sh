#!/bin/bash
# Usage: t791_run.sh fixture|gate|score|report [OUTDIR]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cmd=$1
out=${2:-$here/../results/t791}
mkdir -p "$out"
nice -n 10 uv run -q --python python3.14 --with numpy python -I -B "$here/t791_shapes.py" \
  "$HOME/Source/voynich-log/dl/ivtff/GC2a-n.txt" "$here/../results/t442/t442b_tables.json" "$out" "$cmd"
