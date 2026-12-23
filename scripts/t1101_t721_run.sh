#!/bin/bash
# usage: t721_run.sh PHASE...   (fixture | gate | score | report)
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; S=~/Source/voynich-log-wt/replay/t1101/scripts; OUT=~/Source/voynich-log-wt/replay/t1101/results/t1101/replay
mkdir -p "$OUT"
run() { (cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S/t721_post.py" . "$D/bible" "$S" "$D" "$OUT" "$@"); }
for ph in "$@"; do
  run "$ph" > "$OUT/$ph.log" 2>&1; echo "$ph exit $? $(date +%T)" >> "$OUT/done.$ph.txt"
done
