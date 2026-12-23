#!/bin/bash
# usage: t1226_replay.sh   (runs T769's phases in order, one process at a time)
W=~/Source/voynich-log-wt/replay/t1226; R="bash $W/scripts/t1226_t769_run.sh"; OUT=$W/results/t1226/replay
export VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
step() { "$@"; e=$?; echo "$(date +%T) exit $e: ${*/#$HOME/\~}" >> "$W/results/t1226/commands.log"; }
mkdir -p "$OUT"
step $R fixture
for m in cut cuts plantflat sign space nolen words; do step $R fixture --mutate=$m; done
step $R repro
step $R count
for n in ZL3b IT2a; do step $R gate $n; done
for n in ZL3b IT2a; do step $R score $n; done
step $R report
(cd ~/Source/voynich-research && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$W/scripts/t1226_t769_graph.py") > "$OUT/graph.log" 2>&1
echo "$(date +%T) exit $?: t1226_t769_graph.py" >> "$W/results/t1226/commands.log"
