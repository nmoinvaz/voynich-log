#!/bin/bash
# usage: t822_run.sh V0|V1 WORK   (runs all five producers, at most 3 processes at a time)
V=$1; W=$2
R=~/Source/voynich-research
S=~/Source/voynich-log-wt/t822/scripts/t822_wrap.py
run() { (cd "$R" && PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
  uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S" step "$V" "$W" "$@"); echo "$* exit $?" >> "$W/$V/out/done.txt"; }
lane() { for s in "$@"; do run $s; done; }
lane "f296" "f373" "f763" "f874-fixture" &
lane "f874-gate ZL3b" "f874-score ZL3b" "f874-fa ZL3b" &
lane "f874-gate IT2a" "f874-score IT2a" "f874-fa IT2a" &
wait
run f874-report &
run f880 &
wait
echo "all done" >> "$W/$V/out/done.txt"
