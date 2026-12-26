#!/usr/bin/env bash
# Solver input hashes under five hash seeds, then the positive controls.
source scripts/t1807_env.sh
od=results/t1807
: > $od/inputs.jsonl
for k in 0 1 2 3 4; do
    PYTHONHASHSEED=$k run $od inputs >> $od/inputs.jsonl
    echo "inputs PYTHONHASHSEED=$k exit $?"
done
echo "distinct input sets: $(sort -u $od/inputs.jsonl | wc -l | tr -d ' ')"
shasum -a 256 "$VOYNICH_ANNEAL" | sed "s|$PWD/||" > $od/binary.sha256
run $od control 2>&1
echo "control exit $?"
