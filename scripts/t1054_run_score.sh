#!/bin/bash
# Usage: t478_run_score.sh STAGE [ARG]   (run from ~/v/vr)
R=$(cd "$(dirname "$0")/.." && pwd); O=$R/results/t1054/replay; D=$HOME/Source/voynich-log/dl; mkdir -p $O/logs
PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --with numpy --python 3.14 python -P -s -B -u $R/scripts/t1054_score.py . $D/bible $R/scripts $D $O $D "$@"
