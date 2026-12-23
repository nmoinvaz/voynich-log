#!/bin/bash
# usage: t1214_run.sh OUTDIR PHASE [ARG]
W=$(cd "$(dirname "$0")/.." && pwd); R=~/Source/voynich-research; D=~/Source/voynich-log/dl
OUT=$1; shift
mkdir -p "$OUT"
tag="$1${2:+_$2}"
start=$(date +%s)
(cd "$R" && nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -I -B "$W/scripts/t739_gate.py" . "$D/bible" "$W/scripts" "$D" "$OUT" "$@") > "$OUT/$tag.log" 2>&1
code=$?
echo "$tag exit $code $(($(date +%s) - start))s $(date +%T)" >> "$OUT/done.$tag.txt"
exit $code
