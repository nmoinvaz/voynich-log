#!/bin/sh
# T1240 replay of T812's gate phase, one process at a time. Usage: scripts/t1240_run.sh (from the worktree root)
data="$HOME/Source/voynich-log/dl"
out=results/t1240/replay
mkdir -p "$out/logs"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
py() { nice -n 10 uv run -q --no-project --with numpy python -I -B "$@"; }
for reading in ZL3b IT2a; do
  for lang in A B; do
    py scripts/t812_far.py "$data/ivtff" "$data" "$data/timm_gen" "$out" gate "$reading" "$lang" base > "$out/logs/gate_${reading}_${lang}.log" 2>&1
    echo "gate $reading $lang exit $?"
  done
done
T812_SEED=8120 T812_NBASE=20 py scripts/t1240_extra.py "$data/ivtff" "$out/extra.json" > "$out/logs/extra.log" 2>&1
echo "extra exit $?"
py scripts/t1240_t812_report.py > "$out/logs/report.log" 2>&1
echo "report exit $?"
