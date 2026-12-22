#!/bin/bash
# Usage: t781_run.sh fixture|gate|score|report [OUTDIR]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cmd=$1
out=${2:-$here/../results/t781}
mkdir -p "$out"
nice -n 10 uv run -q --python python3.14 --with numpy python -I -B "$here/t781_stars.py" \
  "$HOME/Source/voynich-research/voynich_20261028/data" "$out" "$cmd"
