#!/bin/bash
# Usage: scripts/t1284_run.sh OUT controls|score   (from the worktree root)
out=$1
stage=$2
repo=$HOME/Source/voynich-research
dl=$HOME/Source/voynich-log/dl
mkdir -p "$out"
log="$out/exit_codes.txt"
run() { nice -n 10 python3.14 -I -B scripts/t1284_run.py "$repo" "$dl" "$out" "$@" > /dev/null; }
note() { echo "$1: exit $2" >> "$log"; }

case $stage in
controls)
  : > "$log"
  nice -n 10 python3.14 -I -B scripts/t1284_check.py "$dl" > "$out/checks.txt"; note checks $?
  run controls ZL3b & a=$!
  run controls IT2a & b=$!
  wait $a; note "controls ZL3b" $?
  wait $b; note "controls IT2a" $?
  run latin; note latin $?
  run gate; note gate $?
  ;;
score)
  if grep -q '^controls: pass$' "$out/controls.txt"; then
    run score ZL3b & a=$!
    run score IT2a & b=$!
    wait $a; note "score ZL3b" $?
    wait $b; note "score IT2a" $?
  else
    echo "score: not run, a control failed" >> "$log"
  fi
  run verdict; note verdict $?
  ;;
*) echo "unknown stage" >&2; exit 2 ;;
esac
