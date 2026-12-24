#!/bin/sh
# t1772_run.sh gate|control|score OUTDIR PARTSDIR [HASHSEED]: run one step, log stderr and exit codes with ~ for the home folder
mode=$1 out=$2 parts=$3 seed=${4:-0}
cd "$(dirname "$0")/.." || exit 1
mkdir -p "$out" "$parts"
run() { PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1772.py "$@" > /dev/null; }
: > "$out/$mode.exit"
code=0
: > "$out/$mode.err"
if [ "$mode" = control ]; then
  run part 0 "$out" "$parts" 2>> "$out/$mode.err" &
  first=$!
  run part 1 "$out" "$parts" 2>> "$out/$mode.err" &
  second=$!
  k=0
  for p in $first $second; do
    wait "$p"; c=$?
    echo "t1772.py part $k PYTHONHASHSEED=$seed exit $c" >> "$out/$mode.exit"
    [ "$c" -eq 0 ] || code=$c
    k=$((k + 1))
  done
  if [ "$code" -eq 0 ]; then
    run control "$out" "$parts" 2>> "$out/$mode.err"; code=$?
    echo "t1772.py control PYTHONHASHSEED=$seed exit $code" >> "$out/$mode.exit"
  fi
else
  run "$mode" "$out" 2>> "$out/$mode.err"; code=$?
  echo "t1772.py $mode PYTHONHASHSEED=$seed exit $code" >> "$out/$mode.exit"
fi
sed -i '' "s|$HOME|~|g" "$out/$mode.err"
exit $code
