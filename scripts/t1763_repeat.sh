#!/bin/sh
# Second full run into an empty folder, then a byte comparison with results/t1763.
# Usage: t1763_repeat.sh <empty folder>
cd "$(dirname "$0")" || exit 1
first=../results/t1763
T1763_OUT=$1
export T1763_OUT PYTHONHASHSEED=1
run() { nice -n 10 python3.14 -B -s "$@"; }
run t1763_counts.py > /dev/null || exit 1
run t1763_selftest.py > "$T1763_OUT"/selftest.txt || exit 1
run t1763_test.py reference || exit 1
run t1763_sim.py check || exit 1
./t1763_sims.sh
[ $? -eq 3 ] || exit 1  # the forecast gate fails
./t1763_shift.sh || exit 1
run t1763_plot.py || exit 1
status=0
count=0
for f in "$T1763_OUT"/*; do
    cmp "$f" "$first/$(basename "$f")" || status=1
    count=$((count + 1))
done
echo "compared $count files, exit $status"
exit $status
