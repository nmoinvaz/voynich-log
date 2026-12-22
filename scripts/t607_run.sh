#!/bin/sh
# t607_run.sh W D R WORKERS PHASE...: T607's phases (gen, control, main, report) at T538's budget, run from voynich-research; R is results/t607
W=$1; D=$2; R=$3; N=$4; shift 4
export VOYNICH_ANNEAL="$W/solver/target/release/anneal" VOYNICH_ORDER=5 VOYNICH_INIT_NOISE=0.001
mkdir -p "$R"
for p in "$@"; do
  if [ "$p" = gen ]; then
    e=0
    for v in t580 no_lift no_runon no_cap six_tables chart_off three_tables t572_ref; do
      PYTHONHASHSEED=0 nice -n 10 ~/.local/bin/python3.14 -P -s -B "$W/scripts/t607_gen.py" . "$D/bible" "$W/scripts" "$D" "$R" "$D" "$v" >> "$R/gen.log" 2>&1 || e=$?
    done
  else
    nice -n 10 ~/.local/bin/python3.14 -P -s -B "$W/scripts/t607_loop.py" . "$D/bible" "$W/scripts" "$D" "$R" "$N" "$p" 1000000 128 > "$R/$p.log" 2>&1
    e=$?
  fi
  echo "$p exit $e $(date +%T)" >> "$R/done.txt"; [ $e -eq 0 ] || exit $e
done
echo "all done" >> "$R/done.txt"
