#!/bin/sh
# t718_run_gate.sh R D OUT READINGS PROCS: gate jobs, PROCS processes at nice 10 (READINGS e.g. "ZL3b IT2a"). R is voynich-research, D is dl/.
R=$1; D=$2; OUT=$3; READINGS=$4; PROCS=$5
S=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT/logs"
export R D OUT S
for rd in $READINGS; do for it in 3 1; do for c in 3 2 1 5 3A; do echo "$rd $c $it"; done; done; done | xargs -P $PROCS -L 1 sh -c '
  (cd "$R" && nice -n 10 uv run -q --no-project --with numpy python -I -B "$S/t718_gate.py" . "$D/bible" "$S" "$D" "$OUT" "$0" "$1" "$2") > "$OUT/logs/gate_$0_$1_$2.log" 2>&1
  echo "gate $0 $1 $2 exit $? $(date +%T)" >> "$OUT/done_gate.txt"'
echo "all gates done $(date +%T)" >> "$OUT/done_gate.txt"
