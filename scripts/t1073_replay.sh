#!/bin/sh
# Usage: t1073_replay.sh OUTDIR (an empty folder; the replay goes in OUTDIR/t513)
W=$(cd "$(dirname "$0")/.." && pwd)
OUT=$1
mkdir -p "$OUT/t513" "$OUT/work"
ln -s "$W/results/t501" "$OUT/t501"
ln -s "$W/results/t510" "$OUT/t510"
gtimeout 10800 nice -n 10 uv run -q --no-project --with numpy python -I -B "$W/scripts/t1073_run.py" \
  "$W/scripts/t513_core_chart.py" "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" \
  "$OUT/work" "$HOME/Source/voynich-log/dl" "$OUT/t513" > "$OUT/t513/t513.log" 2>&1
echo "t513_core_chart.py exit $?" | tee "$OUT/exit.txt"
nice -n 10 uv run -q --no-project --with numpy python -I -B "$W/scripts/t513_graph.py" "$OUT/t513" > "$OUT/graph.txt" 2>&1
echo "t513_graph.py exit $?" | tee -a "$OUT/exit.txt"
