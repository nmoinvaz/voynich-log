#!/bin/sh
# Runs both recounts twice and compares the outputs.
set -eu
cd "$(dirname "$0")/.."
work=$(mktemp -d)
for i in 1 2; do
    mkdir "$work/run$i"
    nice -n 10 python3.14 -I -B scripts/t1605_count.py > "$work/run$i/blind.csv"
    echo "blind run $i exit $?"
    nice -n 10 python3.14 -I -B scripts/t1605_code.py "$work/run$i" > "$work/run$i/summary.txt"
    echo "code run $i exit $?"
done
diff -r "$work/run1" "$work/run2"
echo "diff exit $?"
cmp "$work/run1/blind.csv" results/t1605/blind.csv
echo "cmp with committed blind.csv exit $?"
cp "$work"/run1/* results/t1605/
