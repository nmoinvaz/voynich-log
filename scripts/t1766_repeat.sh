#!/bin/sh
# Second full run into an empty folder, then a byte comparison with results/t1766.
# Usage: t1766_repeat.sh <empty folder>
cd "$(dirname "$0")" || exit 1
first=../results/t1766
T1766_OUT=$1
export T1766_OUT PYTHONHASHSEED=1
run() { nice -n 10 python3.14 -B -s "$@"; }
run t1766_counts.py > /dev/null || exit 1
run t1766_selftest.py > "$T1766_OUT"/selftest.txt || exit 1
run t1766_test.py reference || exit 1
run t1766_sim.py check || exit 1
./t1766_sims.sh || exit 1
run t1766_test.py score || exit 1
run t1766_test.py beside || exit 1
run t1766_posthoc.py || exit 1
run t1766_plot.py || exit 1
status=0
count=0
for f in "$T1766_OUT"/*; do
    cmp "$f" "$first/$(basename "$f")" || status=1
    count=$((count + 1))
done
echo "compared $count files, exit $status"
exit $status
