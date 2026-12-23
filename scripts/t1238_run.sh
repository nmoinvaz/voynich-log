#!/bin/bash
# T1238 replay of T805; run from the worktree root. Commits and pushes after each step.
set -u
ivtff="$HOME/Source/voynich-log/dl/ivtff"
out=results/t1238/replay
log=results/t1238/run.log
py() { nice -n 10 uv run -q --no-project python -I -B "$@"; }
step() {
  name=$1; shift
  start=$(date +%s)
  py "$@" 2>&1 | sed "s#$HOME#~#g" > "$out/$name.log"
  code=${PIPESTATUS[0]}
  echo "$name exit $code $(($(date +%s) - start))s" >> "$log"
  git add "$out" "$log" && git commit -q -m "Add T1238 replay output of $name" && git push -q origin runs/i841-t1238
  [ "$code" -eq 0 ] || exit "$code"
}
mkdir -p "$out"
cp results/t805/plan.md results/t805/plan.sha256 "$out/"
step selftest scripts/t805_strings.py "$ivtff" "$out" selftest
for r in ZL3b IT2a; do step "calibrate_$r" scripts/t805_strings.py "$ivtff" "$out" calibrate "$r"; done
for r in ZL3b IT2a; do step "gate_$r" scripts/t805_strings.py "$ivtff" "$out" gate "$r"; done
for r in ZL3b IT2a; do step "placebo_$r" scripts/t1238_serial.py "$ivtff" "$out" placebo "$r"; done
step score scripts/t805_strings.py "$ivtff" "$out" score
step report scripts/t805_report.py "$out"
echo done >> "$log"
