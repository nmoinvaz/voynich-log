#!/bin/sh
# Size check and power forecast, two processes, then the gates.
cd "$(dirname "$0")" || exit 1
run() { nice -n 10 python3.14 -B -s t1763_sim.py "$@"; }
run 0.3 0 500 & a=$!
run 0.3 500 1000 & b=$!
wait $a || exit 1
wait $b || exit 1
run 0.0 0 500 & a=$!
run 0.0 500 1000 & b=$!
wait $a || exit 1
wait $b || exit 1
run gates
