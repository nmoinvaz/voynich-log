#!/bin/sh
# usage: t1246_run.sh SCRATCH (must not exist)
set -u
[ ! -e "$1" ] || { echo "scratch exists" >&2; exit 2; }
mkdir -p "$1"
SCRATCH=$(cd "$1" && pwd -P)
ROOT=$(cd "$(dirname "$0")/.." && pwd -P)
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1

# The old scripts write beside their own parent folder, so each mode gets a copy of the tree.
for tree in regen verify mutate; do
    mkdir -p "$SCRATCH/$tree/results/t851"
    cp -R "$ROOT/scripts" "$SCRATCH/$tree/scripts"
    cp "$ROOT/results/t162_169.md" "$SCRATCH/$tree/results/"
done
cp "$ROOT"/results/t851/*.csv "$SCRATCH/verify/results/t851/"

run() {
    name=$1 tree=$2 script=$3
    shift 3
    (cd "$SCRATCH/$tree" && nice -n 10 uv run -q --no-project -p 3.14 --with numpy \
        python -I -B "scripts/$script" "$REPO" "$DATA/bible" scripts "$DATA" "$@") \
        >"$SCRATCH/$name.log" 2>&1
    echo "$name $?" | tee -a "$SCRATCH/exits.txt"
}
run gate regen t851_gate.py
run check regen t851_check.py
run verify_gate verify t851_gate.py --verify
run verify_check verify t851_check.py
run mutate mutate t851_gate.py --mutate=margin

OUT="$ROOT/results/t1246/replay"
mkdir -p "$OUT/logs"
cp "$SCRATCH"/regen/results/t851/*.csv "$OUT/"
cp "$SCRATCH/exits.txt" "$OUT/logs/"
for log in "$SCRATCH"/*.log; do
    sed -e "s|$SCRATCH|SCRATCH|g" -e "s|$HOME|~|g" "$log" >"$OUT/logs/$(basename "$log")"
done
(cd "$ROOT" && shasum -a 256 results/t1246/replay/*.csv >"$OUT/texts.sha256")
