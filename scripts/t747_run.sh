#!/bin/bash
# usage: t747_run.sh PHASE [READING SAMPLE]
R=~/v/vr; D=~/w350/dl; S=~/w350/scripts; OUT=~/w350/results/t747
mkdir -p "$OUT"
cd "$R" && nice -n 10 uv run -q --no-project --with numpy python -I -B -u "$S/t747_final.py" . "$D/bible" "$S" "$D" "$OUT" "$@"
