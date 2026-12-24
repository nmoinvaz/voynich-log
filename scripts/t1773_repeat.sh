#!/bin/sh
# Second full run into an empty folder, then a byte comparison with results/t1773.
# Usage: t1773_repeat.sh <empty folder>
cd "$(dirname "$0")" || exit 1
first=../results/t1773
T1773_OUT=$1
export T1773_OUT
run() { nice -n 10 python3.14 -I -B "$@"; }
run t1773_selftest.py > "$T1773_OUT"/selftest.txt || exit 1
for step in counts reference gates score beside; do
    run t1773_run.py $step > /dev/null || exit 1
done
run t1773_posthoc.py > /dev/null || exit 1
run t1773_plot.py > /dev/null || exit 1
status=0
count=0
for f in "$T1773_OUT"/*; do
    cmp "$f" "$first/$(basename "$f")" || status=1
    count=$((count + 1))
done
echo "compared $count files, exit $status"
exit $status
