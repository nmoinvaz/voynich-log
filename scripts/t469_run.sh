#!/bin/sh
# t469_run.sh OUTDIR PHASE [VARIANT ...]: one phase of t469_decode.py from the worktree root, with T538's solver settings.
W=$(cd "$(dirname "$0")/.." && pwd)
OUT=$1; shift
PHASE=$1; shift
export VOYNICH_ANNEAL="$W/solver/target/release/anneal" VOYNICH_ORDER=5 VOYNICH_INIT_NOISE=0.001
export PYTHONHASHSEED="${PYTHONHASHSEED:-0}"
unset VOYNICH_APPROX VOYNICH_NOISE_SET VOYNICH_SHARD VOYNICH_SPECULATE VOYNICH_LANGS VOYNICH_T0 VOYNICH_T1 VOYNICH_GRATE VOYNICH_SRATE
exec nice -n 10 python3.14 -B -s "$W/scripts/t469_decode.py" "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl" "$OUT" "$PHASE" "$@"
