#!/bin/bash
# usage: t702_run.sh PHASE...   (controls | score | report)
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; S=~/Source/voynich-log/scripts; OUT=~/Source/voynich-log/results/t702
run() { (cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S/t702_rho.py" . "$D/bible" "$S" "$D" "$OUT" "$@"); }
for ph in "$@"; do
  case $ph in
    controls)
      for c in a b; do (run controls "$c" > "$OUT/controls_$c.log" 2>&1; echo "controls_$c exit $? $(date +%T)" >> "$OUT/done.txt") & done; wait;;
    controls_a) (run controls a > "$OUT/controls_a.log" 2>&1; echo "controls_a exit $? $(date +%T)" >> "$OUT/done.txt");;
    score)
      for n in ZL3b IT2a; do (run score "$n" > "$OUT/score_$n.log" 2>&1; echo "score_$n exit $? $(date +%T)" >> "$OUT/done.txt") & done; wait;;
    report) run report > "$OUT/report.log" 2>&1; echo "report exit $? $(date +%T)" >> "$OUT/done.txt";;
  esac
done
