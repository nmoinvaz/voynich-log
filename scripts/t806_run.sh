#!/bin/bash
# Usage: t806_run.sh fixture|gate|placebo|score [OUTDIR]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
nice -n 10 uv run -q --python python3.14 --with numpy python -I -B "$here/t806_tie.py" \
  "$HOME/Source/voynich-log/dl/ivtff" "${2:-$here/../results/t806}" "$1"
