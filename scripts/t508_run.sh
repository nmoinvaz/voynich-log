#!/bin/sh
# t508_run.sh W D R WORKERS PHASE...: T508's phases (plant, control, screen), run from voynich-research; R is results/t508
W=$1; D=$2; R=$3; N=$4; shift 4
mkdir -p "$R"
for p in "$@"; do
    PYTHONHASHSEED=0 nice -n 10 ~/.local/bin/python3.14 -P -s -B "$W/scripts/t508_screen.py" . "$D/bible-corpus/bibles" "$W/scripts" "$D" "$R" "$N" "$p" > "$R/$p.log" 2>&1
    e=$?
    echo "$p exit $e $(date +%T)" >> "$R/done.txt"; [ $e -eq 0 ] || exit $e
done
echo "all done" >> "$R/done.txt"
