#!/bin/bash
# Usage: t1115_run.sh, from anywhere. Replays T829 into results/t1115/replay/.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out=$here/../results/t1115/replay
ivtff=$HOME/Source/voynich-log/dl/ivtff
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p "$out"
py() { nice -n 10 uv run -q --no-project --python python3.14 --with numpy python -I -B "$@"; }
step() {
  local name=$1; shift
  echo "$(date '+%F %T') start $name"
  py "$@"
  local code=$?
  echo "$(date '+%F %T') exit $name $code"
  [ $code = 0 ] || exit $code
}
step fixture "$here/t1115_wrap.py" junction "$ivtff" "$out" fixture
step placebo "$here/t1115_wrap.py" junction "$ivtff" "$out" placebo
step gate "$here/t1115_wrap.py" junction "$ivtff" "$out" gate
step score "$here/t1115_wrap.py" junction "$ivtff" "$out" score
step after "$here/t1115_wrap.py" after "$ivtff" "$out"
step graph "$here/t1115_t829_graph.py" "$out"
