#!/bin/bash
# t666_jobs.sh JOBFILE: run t666_glance.py on each line's arguments, two at a time
here=$(cd "$(dirname "$0")/.." && pwd)
export here
xargs -P 2 -L 1 bash -c 'n=$(echo "$*" | tr " " _); log="$here/results/t666/logs/$n.log"
"$here/scripts/t666_run.sh" t666_glance.py "$@" > "$log" 2>&1; echo "exit $?" >> "$log"' _ < "$1"
