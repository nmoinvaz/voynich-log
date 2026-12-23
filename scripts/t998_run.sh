#!/bin/sh
# Usage: t998_run.sh, from the worktree root
S=results/t998/replay
for T in ZL3b-n IT2a-n; do
  for V in "t375_final_forms corrected.md fix.log" "t998_t375_final_forms_686ca25c md first.log"; do
    set -- $V
    perl -e 'alarm 5400; exec @ARGV' nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/$1.py \
      "$HOME/Source/voynich-research" x x "$HOME/Source/voynich-log/dl" voynich_20261028/data/$T.txt $S/t375_$T.$2 > $S/$T.$3
    echo "$1 $T exit $?" >> $S/exit.txt
  done
done
