#!/bin/bash
# usage: t769_run.sh PHASE [READING] [--mutate=NAME]   (fixture | gate | score | report)
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; S=~/Source/voynich-log-wt/replay/t1226/scripts; OUT=~/Source/voynich-log-wt/replay/t1226/results/t1226/replay
mkdir -p "$OUT"
tag="$1${2:+_$2}${3:+_$3}"
(cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S/t769_gap.py" . "$D/bible" "$S" "$D" "$OUT" "$@") > "$OUT/$tag.log" 2>&1
echo "$tag exit $? $(date +%T)" >> "$OUT/done.$tag.txt"
