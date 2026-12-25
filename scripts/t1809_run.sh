#!/bin/bash
# T1809 runs. From the worktree root: t1809_run.sh PHASE SCRATCH
# PHASE is build, control, check1, check2, check3, check4 or unreadable. REPO and DL may be set in the environment.
set -u
here=$(cd "$(dirname "$0")" && pwd)
phase=$1
mkdir -p "$2"
work=$(cd "$2" && pwd)
REPO=${REPO:-$HOME/Source/voynich-research}
DL=${DL:-$HOME/Source/voynich-log/dl}
if [ "$phase" = build ]; then
  CARGO_TARGET_DIR="$work/target" nice -n 10 cargo build --release -j2 --manifest-path "$here/../solver_obj/Cargo.toml"
  echo "build exit $?"
else
  nice -n 10 python3.14 -B -s "$here/t1809_checks.py" "$phase" "$REPO" "$DL" "$work/target/release/anneal_obj" \
    "$work/$phase" "$here/../results/t1809"
  echo "$phase exit $?"
fi
