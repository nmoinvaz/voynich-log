#!/bin/bash
# Usage: t1106_run.sh, from anywhere. Replays T806 into results/t1106/replay/.
set -uo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
out="$root/results/t1106/replay"
log="$root/results/t1106/run.log"
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p "$out"

step() {
  local name=$1 start=$SECONDS code
  shift
  "$@" > "$out/$name.out" 2>&1
  code=$?
  echo "$name exit $code $((SECONDS - start))s" >> "$log"
  return $code
}

for phase in fixture gate placebo score; do
  step "$phase" bash "$root/scripts/t806_run.sh" "$phase" "$out" || exit 1
done
sed "s|^out = .*|out = Path(__file__).resolve().parents[1] / \"results/t1106/replay\"|" \
  "$root/scripts/t806_graph.py" > "$root/scripts/t1106_graph.py"
step graph nice -n 10 uv run -q --python python3.14 python -I -B "$root/scripts/t1106_graph.py"
