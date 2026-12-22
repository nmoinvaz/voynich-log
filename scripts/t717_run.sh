#!/bin/bash
# usage: t717_run.sh PHASE...   (fixture | gate | score)
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; S=~/Source/voynich-log/scripts; OUT=~/Source/voynich-log/results/t717
mkdir -p "$OUT"
run() { (cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S/t717_final.py" . "$D/bible" "$S" "$D" "$@"); }
for ph in "$@"; do
  run "$ph" > "$OUT/$ph.log" 2>&1; echo "$ph exit $? $(date +%T)" >> "$OUT/done.$ph.txt"
done
