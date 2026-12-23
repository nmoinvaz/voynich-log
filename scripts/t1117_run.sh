#!/bin/bash
# usage: t1117_run.sh PHASE...   (gate | score | report)
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; S="$(cd "$(dirname "$0")" && pwd)"; OUT="$S/../results/t1117/replay"; mkdir -p "$OUT"
run() { (cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -I -B "$S/t705_break.py" . "$D/bible" "$S" "$D" "$OUT" "$@"); }
for ph in "$@"; do
  case $ph in
    gate|score)
      for n in ZL3b IT2a; do (run "$ph" "$n" > "$OUT/${ph}_$n.log" 2>&1; echo "${ph}_$n exit $? $(date +%T)" >> "$OUT/done.$ph.txt") & done; wait;;
    report) run report > "$OUT/report.log" 2>&1; echo "report exit $? $(date +%T)" >> "$OUT/done.report.txt";;
  esac
done
