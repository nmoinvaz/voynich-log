#!/usr/bin/env bash
# All 13 solves, the rescoring and the null again, into results/t1832/repeat (not committed).
source scripts/t1832_env.sh
od=results/t1832/repeat
for phase in control score truth null; do
    run $od $phase 2>&1
    code=$?
    echo "$phase exit $code"
    [ $code -eq 0 ] || exit $code
done
