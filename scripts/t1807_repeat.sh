#!/usr/bin/env bash
# All 12 solves and the null again, into results/t1807/repeat.
source scripts/t1807_env.sh
od=results/t1807/repeat
for phase in control score null; do
    run $od $phase 2>&1
    code=$?
    echo "$phase exit $code"
    [ $code -eq 0 ] || exit $code
done
