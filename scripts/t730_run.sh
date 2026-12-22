#!/bin/bash
# usage: t730_run.sh PHASE...   (fixture | gate | score | report)
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; S=~/Source/voynich-log/scripts; OUT=~/Source/voynich-log/results/t730
mkdir -p "$OUT"
[ -d "$D/ivtff" ] || export T730_IVTFF=~/Source/voynich-research/voynich_20261028/data
run() { (cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S/t730_nosplit.py" . "$D/bible" "$S" "$D" "$OUT" "$@"); }
for ph in "$@"; do
  run "$ph" > "$OUT/$ph.log" 2>&1; echo "$ph exit $? $(date +%T)" >> "$OUT/done.$ph.txt"
done
