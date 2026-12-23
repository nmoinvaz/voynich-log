#!/bin/sh
# Usage: t1702_repeat.sh DL EMPTYDIR
# -I ignores PYTHONHASHSEED, so the seeded runs use -s -P instead.
set -eu
dl=$1
tmp=$2
cd "$(dirname "$0")/.."
for name in ZL3b IT2a; do
    for run in 1 2; do
        nice -n 10 python3.14 -I -B scripts/t1702_recount.py "$dl" "$name" "$tmp/$name.run$run.json"
        cmp "$tmp/$name.run$run.json" "results/t1702/recount_$name.json"
        echo "$name run $run identical"
    done
    for seed in 0 1 2 3 4; do
        PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s -P scripts/t1702_recount.py "$dl" "$name" "$tmp/$name.seed$seed.json"
        cmp "$tmp/$name.seed$seed.json" "results/t1702/recount_$name.json"
        echo "$name hash seed $seed identical ($(PYTHONHASHSEED=$seed python3.14 -B -s -P -c 'print(hash("t1702"))'))"
    done
done
cp results/t1702/blind.csv "$tmp/blind.csv"
cp results/t1702/checks.csv "$tmp/checks.csv"
nice -n 10 python3.14 -I -B scripts/t1702_blind.py
cmp "$tmp/blind.csv" results/t1702/blind.csv
nice -n 10 python3.14 -I -B scripts/t1702_checks.py "$dl"
cmp "$tmp/checks.csv" results/t1702/checks.csv
echo "blind.csv and checks.csv identical"
