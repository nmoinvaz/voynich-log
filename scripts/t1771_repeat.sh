#!/bin/sh
# Second full run into an empty folder, then a byte comparison with results/t1771.
# Usage: t1771_repeat.sh <empty folder>
cd "$(dirname "$0")" || exit 1
first=../results/t1771
T1771_OUT=$1
export T1771_OUT
run() { nice -n 10 python3.14 -I -B "$@"; }
run t1771_selftest.py > "$T1771_OUT"/selftest.txt || exit 1
run t1771_run.py counts > /dev/null || exit 1
run t1771_run.py reference > /dev/null || exit 1
# exit 3: the forecast misses its bar, so there is no score step
run t1771_run.py gates > /dev/null
[ $? -eq 3 ] || exit 1
run t1771_plot.py > /dev/null || exit 1
status=0
count=0
for f in "$T1771_OUT"/*; do
    cmp "$f" "$first/$(basename "$f")" || status=1
    count=$((count + 1))
done
echo "compared $count files, exit $status"
exit $status
