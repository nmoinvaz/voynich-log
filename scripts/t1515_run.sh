#!/bin/sh
# Usage: t1515_run.sh DATA_DIR OUT_DIR
set -e
here=$(dirname "$0")
nice -n 10 python3.14 -I -B "$here/t1515_recount.py" "$1" > "$2/blind.txt"
nice -n 10 python3.14 -I -B "$here/t1515_reviewed.py" "$1" "$2" > "$2/reviewed.txt"
nice -n 10 python3.14 -I -B "$here/t1515_toggles.py" "$1" "$2/toggles.csv"
