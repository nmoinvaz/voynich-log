#!/bin/bash
# Replay of T791 into results/t1188/replay. Run from anywhere.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out=$here/../results/t1188/replay
data=$HOME/Source/voynich-log/dl/ivtff/GC2a-n.txt
tables=$here/../results/t442/t442b_tables.json
py() { nice -n 10 uv run -q --no-project --python python3.14 --with numpy python -I -B "$@"; }
mkdir -p "$out/first_gate"
step() {
  local name=$1; shift
  "$@"
  local rc=$?
  echo "$name exit $rc" >> "$out/exits.txt"
  [ $rc -eq 0 ] || exit $rc
}
: > "$out/exits.txt"
fixture() { "$here/t791_run.sh" fixture "$out" > "$out/fixture.log"; }
gate() { "$here/t791_run.sh" gate "$out" > "$out/gate.log"; }
score() { "$here/t791_run.sh" score "$out" > "$out/score.log"; }
linec() { py "$here/t791_linec.py" "$data" "$tables" > "$out/linec.txt"; }
first() { py "$here/t1188_t791_shapes_44d2.py" "$data" "$tables" "$out/first_gate" gate > "$out/first_gate/gate.log"; }
report() { "$here/t791_run.sh" report "$out"; }
graph() { nice -n 10 uv run -q --no-project --python python3.14 python -B "$here/t1188_t791_graph.py" > "$out/graph.log"; }
step fixture fixture
step gate gate
step score score
step report report
step graph graph
step linec linec
step first_gate first
