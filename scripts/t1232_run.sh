#!/bin/bash
# Replays T799 into results/t1232/replay. Usage: scripts/t1232_run.sh  (from the repo root)
set -u
I=$HOME/Source/voynich-log/dl/ivtff
O=results/t1232/replay
L=results/t1232/run.log
mkdir -p "$O"
cp results/t799/plan.md results/t799/plan.sha256 "$O"/
: > "$L"
run() {
  echo "\$ $*" >> "$L"
  nice -n 10 gtimeout 1200 uv run -q --no-project python -I -B "$@" >> "$L" 2>&1
  echo "exit $?" >> "$L"
}
run scripts/t799_quire.py "$I" "$O" selftest
for r in ZL3b IT2a; do run scripts/t799_quire.py "$I" "$O" calibrate $r; done
for r in ZL3b IT2a; do run scripts/t799_quire.py "$I" "$O" gate $r; done
run scripts/t799_quire.py "$I" "$O" score
run scripts/t799_report.py "$O"
sed -i '' "s|$HOME|~|g" "$L"
