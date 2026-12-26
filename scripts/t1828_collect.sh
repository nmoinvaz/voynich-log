#!/bin/sh
# T1828: t1828_collect.sh MACHINE... See t1828_fleet.py.
exec python3.14 -B -s "$(dirname "$0")/t1828_fleet.py" collect "$@"
