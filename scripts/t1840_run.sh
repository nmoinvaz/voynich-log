#!/bin/sh
# Usage: t1840_run.sh WORK OUTDIR STAGE [PYTHONHASHSEED]
here=$(cd "$(dirname "$0")" && pwd)
dl="$HOME/Source/voynich-log/dl"
PYTHONHASHSEED=${4:-0} exec nice -n 10 python3.14 -P -s -B "$here/t1840_scribe.py" \
    "$HOME/Source/voynich-research" "$dl/bible" "$1" "$dl" "$2" "$dl" "$3"
