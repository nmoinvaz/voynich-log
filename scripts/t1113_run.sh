#!/bin/bash
# Usage: t1113_run.sh, from anywhere. Replays every T819 run into results/t1113/replay/.
set -uo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
out="$root/results/t1113/replay"
runs="$out/runs"
dl=$HOME/Source/voynich-log/dl
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p "$runs"

if [ "${1:-}" = job ]; then
  shift
  tag=$(echo "$*" | tr " =-" "___")
  start=$SECONDS
  cd "$HOME/Source/voynich-research" || exit 1
  nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B -u \
    "$root/scripts/t819_gate.py" . "$dl/bible" "$root/scripts" "$dl" "$runs" "$@" > "$runs/$tag.log" 2>&1
  code=$?
  echo "$tag exit $code" >> "$runs/exits.txt"
  echo "$tag exit $code $((SECONDS - start))s" >> "$root/results/t1113/run.log"
  exit 0
fi

{
  for mode in fixed fixed819 binomial weak; do
    for task in t653 t765 t661 t679; do echo "$task $mode"; done
  done
  cat "$root/results/t819/runs/jobs.txt" "$root/results/t819/runs/jobs2.txt"
} | xargs -P 2 -L 1 bash "$root/scripts/t1113_run.sh" job
nice -n 10 python3.14 -I -B "$root/scripts/t819_report.py" "$out" > "$out/report.out" 2>&1
echo "report exit $?" >> "$root/results/t1113/run.log"
