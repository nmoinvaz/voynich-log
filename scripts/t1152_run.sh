#!/bin/bash
# Replays T506's two scripts into results/t1152/replay; neither is patched.
W=$(cd "$(dirname "$0")/.." && pwd); D=$HOME/Source/voynich-log/dl; R=$W/results/t1152/replay
mkdir -p "$R/t506"; work=$(mktemp -d)
# t506_quire_stock.py reads T498's and T503's saved texts from the folders beside OUTDIR
ln -sfn ../../t498 "$R/t498"; ln -sfn ../../t503 "$R/t503"

step() { # name command...
  local name=$1 t=$SECONDS; shift
  "$@" > "$R/$name.log" 2> "$R/$name.err"
  echo "$name exit $? seconds $((SECONDS - t))" | tee -a "$R/run.txt"
}

: > "$R/run.txt"
step t506 env PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B "$W/scripts/t506_quire_stock.py" \
  "$HOME/Source/voynich-research" "$D/bible" "$work" "$D" "$R/t506"
step t506_graph nice -n 10 python3.14 -P -s -B "$W/scripts/t506_graph.py" "$R"
