#!/bin/bash
# Usage: t1229_run.sh
# t775_run.sh gate and score start both readings at once; this runs the same calls one at a time.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out=$here/../results/t1229/replay

run() {
  local rc=0
  nice -n 10 uv run -q --no-project --python python3.14 --with numpy python -I -B "$here/t775_q.py" \
    "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" "$here" "$HOME/Source/voynich-log/dl" "$out" "$@" || rc=$?
  echo "exit $rc: $*" >&2
  return $rc
}

mkdir -p "$out"
cp "$here/../results/t775/notes.md" "$out/notes.md" # hand-written input of the report
run fixture
for m in quppers last strata rate level hits mark match; do
  run fixture "--mutate=$m" >/dev/null 2>&1 && echo "mutate $m: passed" || echo "mutate $m: failed"
done
for phase in gate score; do
  run $phase ZL3b
  run $phase IT2a
done
run report >"$out/report.stdout"
nice -n 10 uv run -q --no-project --python python3.14 python -I -B "$here/t1229_t775_graph.py" >"$out/graph.stdout"
echo "exit $?: graph" >&2
