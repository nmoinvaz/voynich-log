#!/bin/sh
# usage, from the worktree root: t1264_run.sh OUTDIR t1264_recount.py|t1264_phaseb.py
out=$1 script=scripts/$2
run() { nice -n 10 python3.14 -I -B "$script" "$out" "$@"; echo "$* rc=$?"; }
run exact
run boot
for r in ZL3b IT2a; do
  for c in 1 2 3 5 A-1; do run cell $r $c; done
  for g in A B; do run pooled $r $g; done
done
if [ "$2" = t1264_phaseb.py ]; then run unstated; fi
