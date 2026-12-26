#!/bin/bash
# T1812: while process PID runs, commit and push results/t1812 every 10 minutes and post the count of
# finished restarts on issue #1420 every 30. Usage: t1812_backup.sh PID OUTFILE TOTAL
set -u
cd "$(dirname "$0")/.."
pid=$1 rows=$2 total=$3
n=0
while :; do
    wait-arriba pid "$pid" --timeout 10m >/dev/null 2>&1
    rc=$?
    [ $rc = 3 ] || break
    n=$((n + 1))
    git add results/t1812 && git commit -qm "T1812: partial results" && git push -q
    if [ $((n % 3)) = 0 ]; then
        gh issue comment 1420 --repo nmoinvaz/voynich-log -b "running: $(wc -l <"$rows" 2>/dev/null | tr -d ' ') of $total restarts, 2 processes at nice 10, commit $(git rev-parse --short HEAD)"
    fi
done
