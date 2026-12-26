#!/usr/bin/env bash
# The 12 cipher solves, the rescoring and the permuted-key null.
source scripts/t1832_env.sh
od=results/t1832
for phase in score truth null; do
    run $od $phase 2>&1
    code=$?
    echo "$phase exit $code"
    [ $code -eq 0 ] || exit $code
done
