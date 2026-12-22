#!/bin/bash
# usage: t737_run.sh PHASE [READING]...   (fixture | repro | count | gate | score | report | plot)
R=~/v/vr; D=~/w340/dl; S=~/w340/scripts; OUT=~/w340/results/t737
mkdir -p "$OUT"
for ph in "$@"; do
  (cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --with numpy python -I -B "$S/t737_rings.py" . "$D/bible" "$S" "$D" "$OUT" "$ph") > "$OUT/$ph.log" 2>&1
  echo "$ph exit $? $(date +%T)" >> "$OUT/done.$ph.txt"; cat "$OUT/$ph.log"
done
