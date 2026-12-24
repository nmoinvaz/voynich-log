#!/bin/sh
# Size check and power forecast, two processes, then the gates.
cd "$(dirname "$0")" || exit 1
run() { nice -n 10 python3.14 -B -s t1766_sim.py "$@"; }
for shift in 0.0 0.5; do
    run "$shift" 0 500 & a=$!
    run "$shift" 500 1000 & b=$!
    wait $a || exit 1
    wait $b || exit 1
done
run gates
