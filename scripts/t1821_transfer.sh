#!/bin/bash
# T1821 part A. From the worktree root: t1821_transfer.sh PHASE ROOT [HASHSEED]
# PHASE is build, control, fit or score. ROOT holds apply/ and transfer.json (results/t1821 for the kept run).
# WORK (default $TMPDIR/t1821a) holds the binary. REPO and DL may be set in the environment.
set -u
here=$(cd "$(dirname "$0")" && pwd)
phase=$1
work=${WORK:-${TMPDIR:-/tmp}/t1821a}
mkdir -p "$work"
REPO=${REPO:-$HOME/Source/voynich-research}
DL=${DL:-$HOME/Source/voynich-log/dl}
bin=$work/target/release/gibbs_t1801
if [ "$phase" = build ]; then
  CARGO_TARGET_DIR="$work/target" nice -n 10 cargo build --release -j2 --manifest-path "$here/../gibbs_t1801/Cargo.toml"
  echo "build exit $?"
  exit
fi
mkdir -p "$2"
PYTHONHASHSEED=${3:-0} nice -n 10 python3.14 -B -s "$here/t1821_transfer.py" "$REPO" "$DL/bible" "$DL" "$bin" "$2" 2 "$phase"
echo "t1821_transfer.sh $phase: exit $?"
