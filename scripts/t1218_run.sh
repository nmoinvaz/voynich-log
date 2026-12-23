#!/bin/bash
# usage: t751_run.sh PHASE [ARG] [--mutate=NAME]; done file is done.PHASE[_ARG].txt
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; S="$(cd "$(dirname "$0")" && pwd)"; OUT="${T1218_OUT:-$(dirname "$S")/results/t1218/replay}"
mkdir -p "$OUT"
tag="$1${2:+_$2}"
(cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S/t751_join.py" . "$D/bible" "$S" "$D" "$OUT" "$@") > "$OUT/$tag.log" 2>&1
echo "$tag exit $? $(date +%T)" >> "$OUT/done.$tag.txt"
