#!/bin/bash
# Replay T709 from the worktree root; scripts/t709_spaces.py runs unchanged.
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
out=results/t1119/replay
py() { nice -n 10 uv run -q --no-project --with numpy python -I -B "$@"; }
spaces() { py scripts/t709_spaces.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"; }
cap() { perl -e 'alarm shift; exec @ARGV' 3600 "$@"; }
if [ "$1" = spaces ]; then shift; spaces "$@"; exit; fi
: > $out/exits.txt
cap bash "$0" spaces > $out/tables.md; echo "full $?" >> $out/exits.txt
for m in weights position boundary decision prior; do
  cap bash "$0" spaces --mutate=$m > /dev/null 2> $out/mutate_$m.err; echo "mutate=$m $?" >> $out/exits.txt
  grep -E 'Error|assert' $out/mutate_$m.err | tail -1 >> $out/exits.txt
  mv $out/mutate_$m.err ~/.Trash/t1119_mutate_$m.$$.err
done
py scripts/t1119_t709_graph.py; echo "graph $?" >> $out/exits.txt
