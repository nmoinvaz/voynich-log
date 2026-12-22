#!/bin/bash
# Usage: t800_run.sh fixture|gate|score|report [OUTDIR]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cmd=$1
out=${2:-$here/../results/t800}
mkdir -p "$out"
nice -n 10 uv run -q --python python3.14 --with numpy python -I -B "$here/t800_padding.py" \
  "$HOME/Source/voynich-log/dl/ivtff" "$HOME/Source/voynich-research/voynich_phase6/data/timm_generated_text.txt" "$out" "$cmd"
