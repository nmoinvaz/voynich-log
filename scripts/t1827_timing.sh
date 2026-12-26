#!/bin/bash
# One restart of each key on one problem, timed: t1827_timing.sh OUT PROBLEM BINDIR SEED STAGE2
# OUT gets one.report, one.time, two.report and two.time (user, system and wall seconds), and machine.txt.
set -eu
out=$1 prob=$2 bin=$3 seed=$4 stage2=$5
mkdir -p "$out"
{
    echo "nproc $(getconf _NPROCESSORS_ONLN)"
    if [ -r /proc/loadavg ]; then echo "load1 $(cut -d' ' -f1 /proc/loadavg)"; else echo "load1 $(sysctl -n vm.loadavg | awk '{print $2}')"; fi
    echo "solvers_before $(ps -eo args= | grep -cE '[g]ibbs_t18|[t]1820_window\.py')"
} > "$out/machine.txt"
# the problem's S section holds sweeps, T0, hold, greedy and then the seed
LC_ALL=C awk -v seed="$seed" 'f && ++n == 5 { print seed; f = 0; next } $0 == "S" && !seen { f = 1; seen = 1; n = 0 } { print }' "$prob" > "$out/input"
TIMEFORMAT='%3U %3S %3R'
for key in one two; do
    if [ "$key" = one ]; then set -- "$bin/gibbs_t1801" solve; else set -- "$bin/gibbs_t1818" two $stage2; fi
    { time nice -n 10 "$@" < "$out/input" > "$out/$key.report" 2> "$out/$key.err"; } 2> "$out/$key.time"
    echo "$key done: $(cat "$out/$key.time")"
done
