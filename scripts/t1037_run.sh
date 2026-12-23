#!/bin/bash
# Runs the ten committed T385 scripts unchanged, two at a time, into results/t1037/replay/.
# Usage (from the worktree root): scripts/t1037_run.sh WORK
set -u
export REPO="$HOME/Source/voynich-research" DL="$HOME/Source/voynich-log/dl" WORK="$1"
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p results/t1037/replay results/t1037/logs "$WORK"
: > results/t1037/logs/exit_codes.txt
printf '%s\n' a_lists a1p_lists ax_minims b_jars bp_jars bx_list bx_otherlabels c_codenames cp_codenames cx_explore |
xargs -P 2 -n 1 bash -c '
  n=$0; start=$(date +%s)
  nice -n 10 python3.14 -I -B scripts/t385_$n.py "$REPO" "$DL/bible" "$WORK" "$DL" results/t1037/replay/$n.md \
    > /dev/null 2> results/t1037/logs/$n.err
  rc=$?
  echo "$n exit=$rc seconds=$(($(date +%s) - start))" >> results/t1037/logs/exit_codes.txt'
