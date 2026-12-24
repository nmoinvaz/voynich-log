#!/bin/sh
# t1767_posthoc.sh RESULTSDIR AGAINDIR: run the post-hoc reading twice (2 processes), compare, and log with the home folder as ~
mkdir -p "$2"
cd "$(dirname "$0")/.." || exit 1
run() { PYTHONHASHSEED="$1" nice -n 10 python3.14 -B -s scripts/t1767_posthoc.py "$2" "$3" > /dev/null 2> "$4"; }
run 0 "$1" "$1/posthoc.md" "$1/posthoc.err" &
first=$!
run 1 "$1" "$2/posthoc.md" "$2/posthoc.err"
second=$?
wait "$first"
code=$?
sed -i '' "s|$HOME|~|g" "$1/posthoc.err"
cmp "$1/posthoc.md" "$2/posthoc.md"
same=$?
printf 't1767_posthoc.py PYTHONHASHSEED=0 exit %s\nt1767_posthoc.py PYTHONHASHSEED=1 exit %s\ncmp posthoc.md exit %s\n' "$code" "$second" "$same" > "$1/posthoc.exit"
[ "$code$second$same" = 000 ]
