#!/bin/bash
# usage: t1242_replay.sh WORK   (the whole declared replay, one process at a time)
W=$1
H=~/Source/voynich-log-wt/replay/t1242/scripts
export PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
wrap() { nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$H/t822_wrap.py" "$@"; }
for V in V0 V1; do
  wrap tree $V "$W" || exit 1
  nice -n 10 bash "$H/t1242_t822_run.sh" $V "$W"
  cat "$W/$V/out/done.txt"
done
cd ~/Source/voynich-research || exit 1
for s in "f874x-gate ZL3b" "f874x-gate IT2a" "f880x"; do
  wrap step V1 "$W" $s; echo "$s exit $?" | tee -a "$W/V1/out/done.txt"
done
