#!/bin/bash
# usage: t708_run.sh PHASE...   (controls | score | report)
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; S=~/Source/voynich-log/scripts; OUT=~/Source/voynich-log/results/t708
run() { (cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S/t708_glance.py" . "$D/bible" "$S" "$D" "$OUT" "$@"); }
for ph in "$@"; do
  case $ph in
    controls)
      for c in a b c; do (run controls "$c" > "$OUT/controls_$c.log" 2>&1; echo "controls_$c exit $? $(date +%T)" >> "$OUT/done.controls.txt") & done; wait;;
    score)
      for n in ZL3b IT2a; do (run score "$n" > "$OUT/score_$n.log" 2>&1; echo "score_$n exit $? $(date +%T)" >> "$OUT/done.score.txt") & done; wait;;
    report) run report > "$OUT/report.log" 2>&1; echo "report exit $? $(date +%T)" >> "$OUT/done.report.txt";;
  esac
done
