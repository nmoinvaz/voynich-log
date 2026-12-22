#!/bin/bash
# t820_batch.sh JOBFILE: run t820_plant.py on each line's arguments, four at a time
here=$(cd "$(dirname "$0")/.." && pwd)
export here
xargs -P 4 -L 1 bash -c 'n=$(echo "$*" | tr " " _); log="$here/results/t820/logs/$n.log"
"$here/scripts/t820_run.sh" t820_plant.py "$@" > "$log" 2>&1; echo "exit $?" >> "$log"' _ < "$1"
