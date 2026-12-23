#!/bin/bash
# T1697 pipeline. Usage: bash scripts/t1697_run.sh DL OUT [NPERM_SMALL]  (from the worktree root)
# With the third argument, the heavy counts are cut down (hash-seed check only).
DL=$1; R=$2; S=$3
mkdir -p "$R/f1" "$R/f2" "$R/f3" "$R/c"
run() { nice -n 10 python3 -I -B "$@"; }
run scripts/t1697_gate.py "$DL" "$R" > "$R/gate.log" 2>&1
if [ -n "$S" ]; then
  run scripts/t1697_score.py "$DL" "$R" 2000 4000 > "$R/score.log" 2>&1
  run scripts/t1697_gates.py "$DL" "$R/f1" forecast 16971 4 "$S" > "$R/f1/log.txt" 2>&1
  run scripts/t1697_gates.py "$DL" "$R/f2" forecast 16972 4 "$S" > "$R/f2/log.txt" 2>&1
  run scripts/t1697_gates.py "$DL" "$R/f3" forecast 16973 4 "$S" > "$R/f3/log.txt" 2>&1
  run scripts/t1697_gates.py "$DL" "$R/c" control 16974 4 "$S" > "$R/c/log.txt" 2>&1
  run scripts/t1697_gates.py "$DL" "$R/c" null 16975 4 "$S" >> "$R/c/log.txt" 2>&1
  run scripts/t1697_gates.py "$DL" "$R/c" both 16976 4 "$S" >> "$R/c/log.txt" 2>&1
  exit 0
fi
run scripts/t1697_score.py "$DL" "$R" 10000 200000 > "$R/score.log" 2>&1 &
run scripts/t1697_gates.py "$DL" "$R/f1" forecast 16971 334 > "$R/f1/log.txt" 2>&1 &
run scripts/t1697_gates.py "$DL" "$R/f2" forecast 16972 333 > "$R/f2/log.txt" 2>&1 &
run scripts/t1697_gates.py "$DL" "$R/f3" forecast 16973 333 > "$R/f3/log.txt" 2>&1 &
wait
(run scripts/t1697_gates.py "$DL" "$R/c" control 16974 20
 run scripts/t1697_gates.py "$DL" "$R/c" null 16975 20) > "$R/c/log.txt" 2>&1 &
run scripts/t1697_gates.py "$DL" "$R/c" both 16976 200 >> "$R/c/log.txt" 2>&1 &
wait
