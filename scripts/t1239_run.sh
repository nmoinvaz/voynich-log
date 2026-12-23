#!/bin/sh
# Replays T810 into results/t1239/replay. Run from the repo root; two processes at a time.
set -u
dl="$HOME/Source/voynich-log/dl"
out=results/t1239/replay
export dl out
mkdir -p "$out/logs" "$out/pilot811"
cp results/t810/plan.md results/t810/plan.sha256 "$out/"
: > "$out/commands.log"

note() { echo "$1 exit $2" >> "$out/commands.log"; }

np() { nice -n 10 uv run -q --no-project --python python3.14 --with numpy python -I -B "$@"; }

np scripts/t810_register.py "$dl/ivtff" "$dl" "$out" selftest > "$out/logs/selftest.log" 2>&1
note selftest $?

printf '%s\n' "ZL3b base" "ZL3b trim" "ZL3b merge" "IT2a base" "IT2a trim" "IT2a merge" |
  xargs -P 2 -n 2 sh -c '
    log="$out/logs/gate_$0_$1.log"
    nice -n 10 uv run -q --no-project --python python3.14 --with numpy python -I -B \
      scripts/t810_register.py "$dl/ivtff" "$dl" "$out" gate "$0" "$1" > "$log" 2>&1
    rc=$?
    echo $rc >> "$log"
    echo "gate $0 $1 exit $rc" >> "$out/commands.log"
  '
note gates $?

np scripts/t810_register.py "$dl/ivtff" "$dl" "$out" score > "$out/logs/score.log" 2>&1
note score $?

nice -n 10 python3.14 -I -B scripts/t1239_report.py > "$out/logs/report.log" 2>&1
note report $?

T810_SEED=811 np scripts/t810_register.py "$dl/ivtff" "$dl" "$out/pilot811" gate ZL3b base > "$out/logs/pilot811.log" 2>&1
note pilot811 $?
