#!/bin/bash
# usage: t736_run.sh PHASE [ARG]   (fixture | inventory | gate READING | score READING | report); done file is done.PHASE[_ARG].txt
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; S=~/Source/voynich-log-wt/replay/t1213/scripts; OUT=~/Source/voynich-log-wt/replay/t1213/results/t1213/replay
mkdir -p "$OUT"
tag="$1${2:+_$2}"
(cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S/t736_groups.py" . "$D/bible" "$S" "$D" "$OUT" "$@") > "$OUT/$tag.log" 2>&1
echo "$tag exit $? $(date +%T)" >> "$OUT/done.$tag.txt"
