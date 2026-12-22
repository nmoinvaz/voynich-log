#!/bin/bash
# usage: t712_run.sh PHASE...   (fixture | gate | score | report)
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; S=~/Source/voynich-log/scripts; OUT=~/Source/voynich-log/results/t712
run() { (cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S/t712_quires.py" . "$D/bible" "$S" "$D" "$OUT" "$@"); }
export -f run; export R D S OUT
for ph in "$@"; do
  case $ph in
    fixture) run fixture;;
    gate)
      printf '%s\n' "ZL3b 1" "ZL3b 2" "ZL3b 3" "IT2a 1" "IT2a 2" "IT2a 3" | xargs -P 4 -L 1 bash -c 'run gate "$0" "$1" > "$OUT/gate_$0_h$1.log" 2>&1; echo "gate_$0_h$1 exit $? $(date +%T)" >> "$OUT/done.gate.txt"';;
    score)
      for n in ZL3b IT2a; do (run score "$n" > "$OUT/score_$n.log" 2>&1; echo "score_$n exit $? $(date +%T)" >> "$OUT/done.score.txt") & done; wait;;
    report) run report > "$OUT/report.log" 2>&1; echo "report exit $? $(date +%T)" >> "$OUT/done.report.txt";;
  esac
done
