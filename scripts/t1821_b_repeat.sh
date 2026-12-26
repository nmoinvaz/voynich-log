#!/bin/bash
# T1821 part B: solve the kept decoy restarts again, then rescore everything under PYTHONHASHSEED 0 to 4.
# Usage: t1821_b_repeat.sh WORK
set -eu
cd "$(dirname "$0")/.."
work=$1
deg=results/t1821/degrade
dec=results/t1821/decoy
log=$deg/log
note() { echo "t1821_b_repeat.sh: exit $1" >>"$log/exits.txt"; }
trap 'note $?' EXIT
decoy() { nice -n 10 python3.14 -B -s scripts/t1821_decoy.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible "$work" ~/Source/voynich-log/dl "$1" "$2"; }
decoy "$dec" repeat >"$log/repeat.log"
: >"$log/hashseeds.log"
cp "$deg/summary.json" "$work/summary.first"
cp "$deg/shares.svg" "$work/shares.first"
for k in 0 1 2 3 4; do
    again=$work/again/$k
    mkdir -p "$again/degrade" "$again/decoy"
    cp "$deg/controls.json" "$again/degrade/"
    cp "$dec/replay.json" "$again/decoy/"
    PYTHONHASHSEED=$k nice -n 10 python3.14 -B -s scripts/t1821_degrade.py ~/Source/voynich-log/dl/bible/Latin.xml "$again/degrade" run \
        "T1801 clean seed 5=results/t1801/round2/states/blind_seed5.txt" \
        "T1810 clean=$work/t1810_clean.txt" "T1810 noisy=$work/t1810_noisy.txt" >/dev/null
    PYTHONHASHSEED=$k decoy "$again/decoy" report >/dev/null
    PYTHONHASHSEED=$k nice -n 10 python3.14 -B -s scripts/t1821_b_forecast.py >/dev/null
    cmp "$deg/degrade.jsonl" "$again/degrade/degrade.jsonl"
    for f in runs.jsonl problems.json; do cmp "$dec/$f" "$again/decoy/$f"; done
    for f in "$dec"/states/*.txt; do cmp "$f" "$again/decoy/states/$(basename "$f")"; done
    cmp "$deg/summary.json" "$work/summary.first"
    cmp "$deg/shares.svg" "$work/shares.first"
    echo "PYTHONHASHSEED=$k: degraded keys, decoy rows, problems, kept states, summary and graph identical" >>"$log/hashseeds.log"
done
