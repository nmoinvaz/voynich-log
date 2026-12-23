#!/bin/bash
# T765's steps unchanged, into results/t1104/replay; logs each exit code and time.
cd "$(dirname "$0")/.." || exit 1
out=results/t1104/replay
log=results/t1104/run.log
mkdir -p "$out"
step() {
  local start=$SECONDS
  echo "\$ $*" >>"$log"
  "$@" >>"$log" 2>&1
  echo "exit $? after $((SECONDS - start)) s" >>"$log"
}
: >"$log"
step scripts/t765_run.sh fixture "$out"
for m in para class cut; do step scripts/t765_run.sh fixture "$out" --mutate=$m; done
step scripts/t765_run.sh gate "$out"
step scripts/t765_run.sh score "$out"
step scripts/t765_run.sh report "$out"
step nice -n 10 uv run -q --no-project --python python3.14 python -I -B scripts/t1104_graph.py
