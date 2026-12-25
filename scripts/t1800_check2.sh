#!/usr/bin/env bash
# Check 2, then checks 1 and 2 again into an ignored folder, compared byte for byte.
# Run from the worktree root after t1800_check1.sh: bash scripts/t1800_check2.sh
set -u
source scripts/t1800_env.sh
out=results/t1800
again=solver_obj/target/t1800_rerun

check "$out" check2
echo "check2 exit $?"

check "$again" check1 > /dev/null
echo "check1 again exit $?"
check "$again" check2 > /dev/null
echo "check2 again exit $?"

bash scripts/t1800_compare.sh
echo "compare exit $?"
