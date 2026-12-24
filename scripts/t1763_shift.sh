#!/bin/sh
# Raise the planted shift until 970 of 1,000 copies pass, then list the curve.
cd "$(dirname "$0")" || exit 1
out=${T1763_OUT:-../results/t1763}
run() { nice -n 10 python3.14 -B -s t1763_sim.py "$@"; }
for shift in 0.4 0.5 0.6 0.8 1.0; do
    run "$shift" 0 500 & a=$!
    run "$shift" 500 1000 & b=$!
    wait $a || exit 1
    wait $b || exit 1
    passed=$(cat "$out"/sim_"$shift"_*.tsv | awk '{ n += $4 } END { print n }')
    echo "shift $shift: $passed of 1000"
    [ "$passed" -ge 970 ] && break
done
{
    printf 'shift\tcopies below .01\tof\n'
    for shift in 0.0 0.3 0.4 0.5 0.6 0.8 1.0; do
        ls "$out"/sim_"$shift"_*.tsv > /dev/null 2>&1 || continue
        cat "$out"/sim_"$shift"_*.tsv |
            awk -v s="$shift" '{ n += $4 } END { printf "%s\t%d\t%d\n", s, n, NR }'
    done
} > "$out"/curve.tsv
cat "$out"/curve.tsv
