#!/bin/bash
# Usage: t1123_run.sh, from anywhere. Replays T452's jobs, 2 at a time, into results/t1123/replay/.
set -uo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
out="$root/results/t1123/replay"
log="$root/results/t1123/run.log"
repo=$HOME/Source/voynich-research
dl=$HOME/Source/voynich-log/dl
work="${TMPDIR:-/tmp}/t1123_work"

run() { # tag logfile script args...
  local tag=$1 file=$2 script=$3; shift 3
  local start=$SECONDS
  nice -n 10 python3.14 -I -B -u "$root/scripts/$script" "$repo" "$dl/bible" "$work" "$dl" "$out" "$@" > "$file" 2>&1
  local code=$?
  echo "$tag exit $code $((SECONDS - start))s" >> "$log"
  return $code
}

if [ "${1:-}" = job ]; then
  name=$2 seed=$3
  suffix=_$seed
  [ "$seed" = 452 ] && suffix=
  run "texts:$name $seed" "$out/run_$name$suffix.log" t452_mix.py "texts:$name" "$seed"
  exit
fi

[ -e "$out" ] && { echo "$out exists; T452 would resume from its caches" >&2; exit 1; }
mkdir -p "$out" "$work"
run controls "$out/controls.log" t452_mix.py controls || exit 1
{
  echo "Base 452"
  for seed in 452 453 454; do for name in Italian German; do echo "$name $seed"; done; done
} | xargs -P 2 -L 1 bash "$root/scripts/t1123_run.sh" job || exit 1
run score "$out/score.log" t452_score.py 452 453 454
