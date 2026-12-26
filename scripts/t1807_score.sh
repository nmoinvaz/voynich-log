#!/usr/bin/env bash
# The other 8 blind solves, the permuted-key null, then the report.
source scripts/t1807_env.sh
od=results/t1807
run $od score 2>&1
code=$?
echo "score exit $code"
[ $code -eq 0 ] || exit $code
run $od null 2>&1
code=$?
echo "null exit $code"
[ $code -eq 0 ] || exit $code
nice -n 10 python3.14 -B -s scripts/t1807_report.py
echo "report exit $?"
