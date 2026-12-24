#!/bin/sh
# Usage: t1797_run.sh gate|run SECOND_OUTDIR
# Runs a stage into results/t1797 (PYTHONHASHSEED=0) and SECOND_OUTDIR (1), then compares every output.
stage=$1
second=$2
cd "$(dirname "$0")/.." || exit 1
for seed in 0 1; do
  out=results/t1797
  [ "$seed" = 1 ] && out=$second
  mkdir -p "$out"
  env PYTHONHASHSEED=$seed nice -n 10 uv run --no-project --with numpy --with pandas --python 3.14 \
    python -B -s scripts/t1797_order.py "$stage" "$HOME/Source/voynich-research" "$out" > "$out/$stage.log" 2>&1
  code=$?
  echo "$stage PYTHONHASHSEED=$seed exit $code"
  [ "$code" = 0 ] || { tail -20 "$out/$stage.log"; exit "$code"; }
done
status=0
for f in "$second"/*; do
  if cmp "$f" "results/t1797/$(basename "$f")"; then echo "same $(basename "$f")"; else status=1; fi
done
echo "compare exit $status"
exit $status
