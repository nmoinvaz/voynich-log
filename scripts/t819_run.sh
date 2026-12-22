#!/bin/bash
# Usage: t819_run.sh TASK MODE [--reading=NAME]   (log to results/t819/runs/TASK_MODE[_READING].log)
set -u
W=$HOME/w422
tag=$(echo "$*" | tr " =-" "___")
cd "$HOME/v/vr" && nice -n 10 uv run -q --offline --python 3.13 --with numpy python -I -B -u \
  "$W/scripts/t819_gate.py" . "$W/dl/bible" "$W/scripts" "$W/dl" "$W/results/t819/runs" "$@" \
  > "$W/results/t819/runs/$tag.log" 2>&1
echo "$tag exit $?" >> "$W/results/t819/runs/exits.txt"
