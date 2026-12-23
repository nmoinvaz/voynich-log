#!/bin/bash
# Replays T470's five commands into results/t1149/replay; T470's script is not patched.
W=$(cd "$(dirname "$0")/.." && pwd); D=$HOME/Source/voynich-log/dl; R=$W/results/t1149/replay
export VOYNICH_ANNEAL=$W/solver/target/release/anneal
unset VOYNICH_APPROX
mkdir -p "$R"; cd "$HOME/Source/voynich-research" || exit 1

step() { # name outdir nlong phase [moves restarts]
  local name=$1 out=$2 nlong=$3 t=$SECONDS; shift 3
  T470_NLONG=$nlong nice -n 10 python3.14 -I -B "$W/scripts/t470_long_signs.py" . "$D/bible" "$W/scripts" "$D" "$out" 2 "$@" > "$R/$name.log" 2>&1
  echo "$name exit $? seconds $((SECONDS - t))" | tee -a "$R/run.txt"
}

: > "$R/run.txt"
step gate_4m8 "$R" 10 gate
step gate_16m32 "$R" 10 gate 16000000 32
step exploratory_plain_4m8 "$R/exploratory_plain_4m8" 0 gate
step exploratory_plain_16m32 "$R/exploratory_plain_16m32" 0 gate 16000000 32
step report "$R" 10 report
echo "all done" | tee -a "$R/run.txt"
