#!/bin/bash
# T1811 runs. From the worktree root: t1811_run.sh PHASE SCRATCH
# PHASE is build, control, check1, check2, check3, check4 or repeat (every phase again, byte-compared).
# REPO and DL may be set in the environment.
set -u
here=$(cd "$(dirname "$0")" && pwd)
phase=$1
mkdir -p "$2"
work=$(cd "$2" && pwd)
REPO=${REPO:-$HOME/Source/voynich-research}
DL=${DL:-$HOME/Source/voynich-log/dl}
kept=$here/../results/t1811
bin=$work/target/release/gibbs_t1801
check() {
  nice -n 10 python3.14 -B -s "$here/t1811_checks.py" "$1" "$REPO" "$DL" "$bin" "$work/$2" "$3"
  echo "$1 exit $?"
}
case $phase in
build)
  CARGO_TARGET_DIR="$work/target" nice -n 10 cargo build --release -j2 --manifest-path "$here/../gibbs_t1801/Cargo.toml"
  echo "build exit $?" ;;
repeat)
  bad=0
  for p in control check1 check2 check3 check4; do
    check "$p" "again_$p" "$work/again"
    cmp "$kept/$p.jsonl" "$work/again/$p.jsonl" || bad=1
  done
  for p in control check1 check2; do
    for f in "$work/$p"/out/*; do
      cmp "$f" "$work/again_$p/out/$(basename "$f")" || bad=1
      echo "compared $p/$(basename "$f")"
    done
  done
  echo "repeat: $([ $bad = 0 ] && echo all byte-identical || echo DIFFERENCES)"
  exit $bad ;;
*)
  check "$phase" "$phase" "$kept" ;;
esac
