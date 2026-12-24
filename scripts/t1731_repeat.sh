#!/bin/sh
# Make counts, forecast and the post hoc forecast again under another hash seed, and compare.
# Usage: t1731_repeat.sh DL SCRATCH
set -eu
dl=$1 scratch=$2
here=$(dirname "$0")
out=$here/../results/t1731
export PYTHONHASHSEED=1
nice -n 10 python3.14 -B -s "$here/t1731.py" counts "$dl" "$scratch"
cmp "$out/counts.json" "$scratch/counts.json"
cmp "$out/order.json" "$scratch/order.json"
sh "$here/t1731_parts.sh" forecast "$dl" "$scratch" "$scratch/parts" > "$scratch/forecast.log"
cmp "$out/forecast.json" "$scratch/forecast.json"
nice -n 10 python3.14 -B -s "$here/t1731_pooled.py" "$dl" 0 "$scratch/parts" &
first=$!
nice -n 10 python3.14 -B -s "$here/t1731_pooled.py" "$dl" 1 "$scratch/parts" &
second=$!
wait "$first"
wait "$second"
python3.14 -B -s "$here/t1731_pooled.py" merge "$scratch" "$scratch/parts"
cmp "$out/pooled_forecast.json" "$scratch/pooled_forecast.json"
echo identical
