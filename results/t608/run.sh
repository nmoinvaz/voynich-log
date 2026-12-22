#!/bin/sh
# usage: run.sh controls|grid|verdict  (from the archive root; sections A and B side by side)
WT=$(cd "$(dirname "$0")/../.." && pwd)
for L in A B; do
  PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B "$WT/scripts/t608_short_joins.py" . /Users/nathan/Source/voynich-log/dl/bible "$WT/scripts" \
    /Users/nathan/Source/voynich-log/dl "$WT/results/t608" /Users/nathan/Source/voynich-log/dl $L "$1" > "$WT/results/t608/${1}_$L.log" 2>&1 &
  eval "P$L=\$!"
done
wait $PA; a=$?; wait $PB; b=$?
echo "A $a B $b"; [ $a = 0 ] && [ $b = 0 ]
