#!/bin/bash
set -euo pipefail
base=f0db590f31e72434bfef1b1cb43dbcf2f11e50b6
repo=~/Source/voynich-research
dl=~/Source/voynich-log/dl
py=~/Source/negative-mass/.venv/bin/python3
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
test "$(git -C "$repo" rev-parse HEAD)" = 816e49d80f5451d258511b551060feb070ea9d41
git -C "$repo" diff --exit-code HEAD -- voynich_20261028/data
git diff --exit-code "$base" -- scripts/t748*.py results/t748
work=$(mktemp -d)
echo "Scratch $work"
git archive "$base" scripts results/t442/t442b_tables.json results/t663/tables.md results/t748/sources.md | tar -x -C "$work"
old=$PWD/results/t748
out=$PWD/results/t1177/replay
test ! -e "$out"
cd "$work"
dest=results/t748
run_zl_audit() {
    "$py" -I -B scripts/t748_marks.py "$repo" "$dl/bible" scripts "$dl" "$@"
}
expect_failure() {
    local reason=$1 status
    shift
    if "$@" >fault.out 2>fault.err; then
        echo "Missed $reason" >&2
        exit 1
    else
        status=$?
    fi
    tail -n 1 fault.err
    test "$status" = 1
    test "$(tail -n 1 fault.err)" = "ValueError: $reason"
}
run_zl_audit gate > "$dest/gate.md"
cmp "$old/gate.md" "$dest/gate.md"
expect_failure 'native offset' run_zl_audit score --mutate=offset
expect_failure 'multiple matches' run_zl_audit score --mutate=duplicate
expect_failure cutoffs run_zl_audit score --mutate=threshold
expect_failure 'frozen inventory' run_zl_audit score --mutate=inventory
expect_failure 'frozen gate' run_zl_audit score --mutate=gate
run_zl_audit score > "$dest/tables.md"
python3 -I -B scripts/t748_verify.py "$dl" > "$dest/early.md"
expect_failure 'source comma' python3 -I -B scripts/t748_verify.py "$dl" --mutate=comma
python3 -I -B scripts/t748_graph.py > graph.md
mkdir "$out"
cp "$dest"/{gate.md,tables.md,marks.csv,loci.csv,early.md,t748.svg} "$out/"
cp graph.md "$out/"
for name in gate.md tables.md marks.csv loci.csv early.md t748.svg; do
    if cmp "$old/$name" "$out/$name"; then
        echo "Identical $name"
    else
        echo "Different $name"
        diff -u "$old/$name" "$out/$name" || test "$?" = 1
    fi
done
