#!/bin/sh
# judged recount twice, the check table, and hash seeds 0 to 4
# arguments: data folder, scratch folder
set -e
out=results/t1587
nice -n 10 python3 -I -B scripts/t1587_conv.py "$1" "$out/judged"
nice -n 10 python3 -I -B scripts/t1587_conv.py "$1" "$2/judged2"
cmp "$out/judged/counts.json" "$2/judged2/counts.json"
echo judged identical
nice -n 10 python3 -I -B scripts/t1587_checks.py "$out/judged/counts.json" "$out/blind/counts.json" "$out/checks.csv"
nice -n 10 python3 -I -B scripts/t1587_checks.py "$2/judged2/counts.json" "$out/blind/counts.json" "$2/checks2.csv" > /dev/null
cmp "$out/checks.csv" "$2/checks2.csv"
echo checks identical
for k in 0 1 2 3 4; do
    env PYTHONHASHSEED=$k nice -n 10 python3.14 -B -s scripts/t1587_conv.py "$1" "$2/hash$k" 1 2> /dev/null
done
for k in 1 2 3 4; do cmp "$2/hash0/counts.json" "$2/hash$k/counts.json"; done
echo hash seeds 0 to 4 identical
