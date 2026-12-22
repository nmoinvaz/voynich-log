#!/bin/sh
# t689_run.sh R D OUT: score, size-matched resample and leave-one-quire-out jobs, 4 processes at nice 10. R is voynich-research, D is dl/.
R=$1; D=$2; OUT=$3
S=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT/logs"
export R D OUT S
{
  echo "score ZL3b -"; echo "score IT2a -"
  for c in 1/A 2/B 3/B; do for r in ZL3b IT2a; do echo "resample $r $c"; done; done
  for c in 1/A 2/B 3/B; do for r in ZL3b IT2a; do echo "loqo $r $c"; done; done
} | xargs -P 4 -L 1 sh -c '
  phase=$0; reading=$1; cell=$2
  if [ "$cell" = - ]; then arg=""; name="$phase-$reading"; else arg="--cell=$cell"; name="$phase-$reading-$(echo "$cell" | tr / _)"; fi
  (cd "$R" && nice -n 10 uv run -q --no-project --with numpy python -I -B "$S/t689_hands.py" . "$D/bible" "$S" "$D" "$OUT" "$phase" "$reading" $arg) > "$OUT/logs/$name.log" 2>&1
  echo "$name exit $? $(date +%T)" >> "$OUT/done.txt"'
echo "all done $(date +%T)" >> "$OUT/done.txt"
