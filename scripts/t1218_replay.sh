#!/bin/bash
# runs every T751 phase in its original order, one process at a time
S="$(cd "$(dirname "$0")" && pwd)"; OUT="$(dirname "$S")/results/t1218/replay"
run() { "$S/t1218_run.sh" "$@"; }
run fixture
for m in join edge rank line tail; do run fixture "--mutate=$m"; done
for c in 0 1 2 3; do run gate "$c"; done
run gate_report
for p in score post; do for s in All A B; do run "$p" "$s"; done; done
run report
(cd ~/Source/voynich-research && nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S/t1218_graph.py") > "$OUT/graph.log" 2>&1
echo "graph exit $? $(date +%T)" >> "$OUT/done.graph.txt"
