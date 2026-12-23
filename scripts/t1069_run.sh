#!/bin/bash
# Usage: t1069_run.sh SCRATCH  (replays T510 into results/t1069/replay)
W=$(cd "$(dirname "$0")/.." && pwd); SCRATCH=$1; R=$W/results/t1069/replay; O=$R/t510; D=$HOME/Source/voynich-log/dl
mkdir -p "$O" "$SCRATCH/work"
ln -sfn ../../t501 "$R/t501"   # the scripts read ../t501 beside their output folder
py() { nice -n 10 perl -e 'alarm shift; exec @ARGV' 1800 uv run -q --no-project --with numpy python -I -B "$@"; }
py "$W/scripts/t1069_one_worker.py" "$W/scripts/t510_suffix_chart.py" "$HOME/Source/voynich-research" "$D/bible" "$SCRATCH/work" "$D" "$O" > "$O/t510.log" 2>&1
e=$?; echo "t510_suffix_chart exit $e"; [ $e -eq 0 ] || exit $e
py "$W/scripts/t510_graph.py" "$O" > "$R/graph.log" 2>&1
e=$?; echo "t510_graph exit $e"; exit $e
