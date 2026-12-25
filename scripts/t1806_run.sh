#!/bin/sh
# t1806_run.sh PHASE OUT [DATA]: PHASE is control, build, check or replay; OUT takes the logs and results
W=$(cd "$(dirname "$0")/.." && pwd)
REPO=$HOME/Source/voynich-research
DL=$HOME/Source/voynich-log/dl
export PYTHONHASHSEED=0
run() { nice -n 10 python3.14 -B -s "$W/scripts/t1806_bench.py" "$REPO" "$DL/bible" "$DL" "$D" "$@"; }
case $1 in
control)
  D=${3:-$DL/t1806_bench}
  run control latin900 > "$2/control_latin900.json" & a=$!
  run control pliny900 > "$2/control_pliny900.json" & b=$!
  wait $a; x=$?; wait $b; y=$?
  echo "control latin900 exit $x, pliny900 exit $y"
  [ $x -eq 0 ] && [ $y -eq 0 ] ;;
build)
  D=$3
  run gen fresh1 > "$2/gen_fresh1.json" & a=$!
  run gen fresh2 > "$2/gen_fresh2.json" & b=$!
  wait $a; x=$?; wait $b; y=$?
  run gen fresh3 > "$2/gen_fresh3.json"; z=$?
  run gen t535 > "$2/gen_t535.json"; s=$?
  run gen pliny > "$2/gen_pliny.json"; t=$?
  echo "gen exits $x $y $z $s $t"
  [ $x$y$z$s$t = 00000 ] || exit 3
  run noise > "$2/noise.json"; n=$?
  echo "noise exit $n"
  exit $n ;;
check)
  D=$3
  for k in 0 1 2 3 4; do
    PYTHONHASHSEED=$k nice -n 10 python3.14 -B -s "$W/scripts/t1806_check.py" "$REPO" "$DL/bible" "$DL" "$D" \
      "$HOME/Source/voynich-log/results/objective_forecast/states" "$2/seed$k" scores > "$2/check_seed$k.log"
    echo "check seed $k exit $?"
  done
  for k in 1 2 3 4; do
    cmp "$2/seed0/checks.csv" "$2/seed$k/checks.csv" && cmp "$2/seed0/states.csv" "$2/seed$k/states.csv" || exit 4
  done
  echo "five hash seeds identical"
  cat "$2/check_seed0.log" ;;
replay)
  D=$3
  nice -n 10 python3.14 -B -s "$W/scripts/t1806_check.py" "$REPO" "$DL/bible" "$DL" "$D" - "$2" replay ;;
esac
