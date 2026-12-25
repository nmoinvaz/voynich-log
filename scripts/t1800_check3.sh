#!/usr/bin/env bash
# Check 3: time the solves, then apply the plan's bars. Run from the worktree root after t1800_check1.sh.
# Usage: bash scripts/t1800_check3.sh [RAWFILE]  (RAWFILE defaults to check3.jsonl, written in results/t1800/)
set -u
source scripts/t1800_env.sh
out=results/t1800
raw=${1:-check3.jsonl}
echo "start $(date -u '+%F %H:%M') UTC, load$(uptime | sed 's/.*load averages*://')"
check "$out" check3 "$raw"
echo "check3 exit $?"
echo "end $(date -u '+%F %H:%M') UTC, load$(uptime | sed 's/.*load averages*://')"
check "$out" report "$raw"
echo "report exit $?"
