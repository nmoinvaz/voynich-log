#!/bin/bash
# usage: t771_run.sh PHASE [READING] [--mutate=NAME]   (fixture | gate | score | report)
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; S="$(cd "$(dirname "$0")" && pwd)"; OUT="$(dirname "$S")/results/t1227/replay"
mkdir -p "$OUT"
tag="$1${2:+_$2}${3:+_$3}"
(cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -I -B "$S/t771_reuse.py" . "$D/bible" "$S" "$D" "$OUT" "$@") > "$OUT/$tag.log" 2>&1
echo "$tag exit $? $(date +%T)" >> "$OUT/done.$tag.txt"
