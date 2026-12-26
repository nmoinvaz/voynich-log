#!/bin/sh
# Runs one stage of scripts/t1836_scribe.py. Usage: t1836_run.sh WORK OUTDIR STAGE
here=$(cd "$(dirname "$0")" && pwd)
PYTHONHASHSEED=0 exec nice -n 10 python3.14 -P -s -B "$here/t1836_scribe.py" ~/Source/voynich-research \
  ~/Source/voynich-log/dl/bible "$1" ~/Source/voynich-log/dl "$2" ~/Source/voynich-log/dl "$3"
