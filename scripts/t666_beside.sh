#!/bin/bash
# t666_beside.sh: T649's beside step (MI z, q above ch) on every T666 text, two at a time
here=$(cd "$(dirname "$0")/.." && pwd)
export here
for w in w0 w05 w1 w2; do for L in A B; do for s in 980 981 982 983 984; do echo "$L $w $s"; done; done; done |
xargs -P 2 -L 1 bash -c 'log="$here/results/t666/logs/beside_$1_$2_$3.log"
"$here/scripts/t666_run.sh" t649_report.py beside "$@" > "$log" 2>&1; echo "exit $?" >> "$log"' _
