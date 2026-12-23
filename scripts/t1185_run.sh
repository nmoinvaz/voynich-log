#!/bin/bash
# T787's scripts, unchanged, into results/t1185/replay/. Run from the repo root.
D="$HOME/Source/voynich-log/dl/ivtff"
O=results/t1185/replay
mkdir -p "$O/logs"
cp results/t787/plan.md results/t787/plan.sha256 "$O/"   # inputs that score checks
run() {
  local log=$1; shift
  nice -n 10 python3.14 -I -B "$@" > "$O/logs/$log"
  local rc=$?
  echo "$rc  python3.14 -I -B $*" | sed "s|$HOME|~|g" >> "$O/exit.log"
  return "$rc"
}
: > "$O/exit.log"
run selftest.log scripts/t787_sheet.py "$D" "$O" selftest &&
run gate.log     scripts/t787_sheet.py "$D" "$O" gate &&
run score.log    scripts/t787_sheet.py "$D" "$O" score &&
run report.log   scripts/t787_report.py "$O"
