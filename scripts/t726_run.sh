#!/bin/bash
# usage: t726_run.sh PHASE [READING]...   (fixture | repro | count | gate | score | report | plot)
R=~/v/vr; D=~/w329/dl; S=~/w329/scripts; OUT=~/w329/results/t726
mkdir -p "$OUT"
for ph in "$@"; do
  (cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --with numpy python -I -B "$S/t726_labels.py" . "$D/bible" "$S" "$D" "$OUT" "$ph") > "$OUT/$ph.log" 2>&1
  echo "$ph exit $? $(date +%T)" >> "$OUT/done.$ph.txt"; cat "$OUT/$ph.log"
done
