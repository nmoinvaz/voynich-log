#!/bin/sh
# usage: t955_unstated.sh DATA_DIR OUT_DIR  (one unstated step changed at a time from the plan's defaults)
exec nice -n 10 python3 -I -B "$(dirname "$0")/t955_recount.py" "$1" "$2" --sweep
