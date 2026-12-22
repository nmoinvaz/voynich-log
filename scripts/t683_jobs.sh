#!/bin/bash
# t683_jobs.sh STEP JOBFILE: run t683_STEP on each line's arguments, four at a time (STEP is glance or beside)
here=$(cd "$(dirname "$0")/.." && pwd)
export here STEP=$1
mkdir -p "$here/results/t683/logs"
xargs -P 4 -L 1 bash -c 'n=$STEP-$(echo "$*" | tr " " _); log="$here/results/t683/logs/$n.log"
if [ "$STEP" = glance ]; then "$here/scripts/t683_run.sh" t683_glance.py "$@" > "$log" 2>&1
else "$here/scripts/t683_run.sh" t649_report.py beside "$@" > "$log" 2>&1; fi; echo "exit $?" >> "$log"' _ < "$2"
