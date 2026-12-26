#!/bin/sh
# T1818. Usage: sh scripts/t1818_run.sh SCRATCH PHASE [PASS]
here=$(cd "$(dirname "$0")/.." && pwd)
exec nice -n 10 python3.14 -B -s "$here/scripts/t1818_run.py" ~/Source/voynich-research ~/Source/voynich-log/dl/bible ~/Source/voynich-log/dl "$1" "$here/results/t1818" "$2" $3
