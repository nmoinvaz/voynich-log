#!/bin/sh
# Usage: t1585_pilot.sh DL_DIR
cd "$(dirname "$0")/.." || exit 1
uptime
nice -n 10 python3.14 -I -B scripts/t1585_pilot.py "$1" results/t1585/pilot.txt
