#!/bin/bash
# Commit and push the solve log every 10 minutes, for up to half an hour or until the solver ends.
# Usage: t1821b_tick.sh WORK SOLVE_PID
set -u
cd "$(dirname "$0")/.."
log=results/t1821/degrade/log/solve.log
for _ in 1 2 3; do
    wait-arriba pid "$2" --timeout 10m >/dev/null 2>&1
    rc=$?
    git add "$log" 2>/dev/null
    if ! git diff --cached --quiet; then
        git commit -qm "T1821: log the decoy restarts so far" && git push -q
    fi
    [ $rc = 3 ] || break
done
echo "restarts done: $(wc -l <"$log") of 48; solver $(kill -0 "$2" 2>/dev/null && echo running || echo ended)"
grep -E 'solve: exit' results/t1821/degrade/log/exits.txt || true
uptime
