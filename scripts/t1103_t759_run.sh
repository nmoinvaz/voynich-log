#!/bin/bash
# usage: t759_run.sh PHASE [READING] [--mutate=NAME]   (fixture | gate | score | report)
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; W="$(cd "$(dirname "$0")/.." && pwd)"; S="$W/scripts"; OUT="$W/results/t1103/replay"
mkdir -p "$OUT"
tag="$1${2:+_$2}"
(cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S/t759_ends.py" . "$D/bible" "$S" "$D" "$OUT" "$@") > "$OUT/$tag.log" 2>&1
echo "$tag exit $? $(date +%T)" >> "$OUT/done.$tag.txt"
