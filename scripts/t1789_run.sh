#!/bin/bash
# T1789: run the score step under PYTHONHASHSEED 0 and 4 and compare the outputs.
# Usage: t1789_run.sh WORKDIR
set -u
cd "$(dirname "$0")/.." || exit 1
work=$1
codes=""
for k in 0 4; do
    mkdir -p "$work/h$k"
    PYTHONHASHSEED=$k nice -n 10 python3.14 -B -s scripts/t1789_score.py "$work/h$k/texts" > "$work/h$k/score.log" 2> "$work/h$k/score.err"
    e=$?
    codes+="seed $k: $e, "
    if [ "$e" != 0 ]; then tail -20 "$work/h$k/score.err"; echo "${codes%, }" > results/t1789/score.exit; exit "$e"; fi
    cp results/t1789/score.json results/t1789/score.md "$work/h$k/"
    date
done
cmp "$work/h0/score.json" "$work/h4/score.json" && cmp "$work/h0/score.md" "$work/h4/score.md"
c=$?
echo "${codes}cmp: $c" > results/t1789/score.exit
cat results/t1789/score.exit
exit $c
