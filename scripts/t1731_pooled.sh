#!/bin/sh
# The post hoc forecast as two processes.
# Usage: t1731_pooled.sh DL OUT SCRATCH
set -eu
dl=$1 out=$2 scratch=$3
here=$(dirname "$0")
export PYTHONHASHSEED=0
nice -n 10 python3.14 -B -s "$here/t1731_pooled.py" "$dl" 0 "$scratch" &
first=$!
nice -n 10 python3.14 -B -s "$here/t1731_pooled.py" "$dl" 1 "$scratch" &
second=$!
wait "$first"
wait "$second"
python3.14 -B -s "$here/t1731_pooled.py" merge "$out" "$scratch"
