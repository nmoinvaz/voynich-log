#!/bin/bash
# While the solver runs: commit and push its log every 10 minutes and post a progress comment every 30.
# Usage: t1821_b_tick.sh SOLVE_PID
set -u
cd "$(dirname "$0")/.."
log=results/t1821/degrade/log/solve.log
i=0
while [ $i -lt 48 ]; do
    wait-arriba pid "$1" --timeout 10m >/dev/null 2>&1
    rc=$?
    i=$((i + 1))
    git add "$log"
    if ! git diff --cached --quiet; then
        git commit -qm "T1821: log the decoy restarts so far" && git push -q
    fi
    [ $rc = 3 ] || break
    if [ $((i % 3)) = 0 ]; then
        n=$(wc -l <"$log" | tr -d ' ')
        load=$(uptime | sed 's/.*averages*: //')
        gh issue comment 1429 --repo nmoinvaz/voynich-log --body "Part B: $n of 48 decoy restarts done, 2 processes at nice 10. Machine load $load. Commit $(git rev-parse --short HEAD)." >/dev/null
    fi
done
echo "restarts done: $(wc -l <"$log") of 48; solver $(kill -0 "$1" 2>/dev/null && echo running || echo ended)"
tail -1 results/t1821/degrade/log/exits.txt
