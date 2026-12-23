#!/bin/bash
# usage: t1242_companions.sh WORK   (the 1,000-draw companions left out of the first subset)
W=$1
H=~/Source/voynich-log-wt/replay/t1242/scripts
export PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd ~/Source/voynich-research || exit 1
for s in "V0 f874x-gate ZL3b" "V0 f874x-gate IT2a" "V0 f880x" "V0 f763x" "V1 f763x"; do
  set -- $s
  nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$H/t822_wrap.py" step $1 "$W" $2 $3
  echo "$s exit $?" | tee -a "$W/companions.txt"
done
