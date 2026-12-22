#!/bin/bash
# Usage: t478_run_score.sh STAGE [ARG]   (run from ~/v/vr)
R=~/w94; O=$R/results/t478; mkdir -p $O/logs
PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --with numpy python -P -s -B -u $R/scripts/t478_score.py . $R/dl/bible $R/scripts $R/dl $O $R/dl "$@"
