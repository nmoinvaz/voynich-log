#!/bin/bash
# Every rerun, both rank versions, one command at a time. Usage: t1598_all.sh WORKDIR PASS
set -u
work=$1 pass=$2
one=$(dirname "$0")/t1598_one.sh
failed=0
run() { "$one" "$work" "$@" "$pass" || failed=1; }
for ranks in original average; do
  for k in 0 1 2 3 4; do
    run logged "$ranks" t066_stream "$k"
    run committed "$ranks" t066_stream "$k"
    run committed "$ranks" t177_183 "$k"
    run committed "$ranks" t487_sweep "$k"
  done
  run committed "$ranks" t498_sheet_mutate 0
done
exit $failed
