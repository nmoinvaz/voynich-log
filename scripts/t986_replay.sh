#!/bin/sh
# Run from the worktree root. Usage: sh scripts/t986_replay.sh SCRATCH
set -e
W=$1; D="$HOME/Source/voynich-log/dl"; R="$W/res"
mkdir -p "$R/t524" "$W/work"
ln -sfn "$PWD/results/t515" "$R/t515"
ln -sfn "$PWD/results/t509" "$R/t509"
set -- "$HOME/Source/voynich-research" "$D/bible" "$W/work" "$D" "$R/t524"
PY="nice -n 10 uv run -q --no-project --with numpy python"
PYTHONHASHSEED=0 gtimeout 1800 $PY -P -s -B scripts/t986_run.py scripts/t524_one_cipher.py "$@" > "$W/run.log" 2>&1
echo "t524_one_cipher.py exit 0"
gtimeout 600 $PY -I -B scripts/t524_graph.py "$@" > "$W/graph.out" 2>&1
echo "t524_graph.py exit 0"
