#!/usr/bin/env bash
# The ciphers, solver input hashes under five hash seeds, then the positive control.
source scripts/t1832_env.sh
od=results/t1832
prep > /dev/null
code=$?
echo "prep exit $code"
[ $code -eq 0 ] || exit $code
: > $od/inputs.jsonl
for k in 0 1 2 3 4; do
    PYTHONHASHSEED=$k run $od inputs >> $od/inputs.jsonl
    echo "inputs PYTHONHASHSEED=$k exit $?"
done
sets=$(sort -u $od/inputs.jsonl | wc -l | tr -d ' ')
echo "distinct input sets: $sets"
[ "$sets" = 1 ] || exit 4
shasum -a 256 "$VOYNICH_ANNEAL" | sed "s|$PWD/||" > $od/binary.sha256
run $od control 2>&1
code=$?
echo "control exit $code"
exit $code
