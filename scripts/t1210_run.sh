#!/bin/bash
# Replays T720 into results/t1210/replay. Run from the worktree root.
ROOT=$PWD; S=$ROOT/scripts; OUT=$ROOT/results/t1210/replay; LOG=$OUT/logs
REPO=$HOME/Source/voynich-research; DL=$HOME/Source/voynich-log/dl; BIB=$DL/bible
mkdir -p "$LOG"
py() { uv run -q --no-project --with numpy python -I -B "$@"; }
step() { # name log script mode...
  local name=$1 log=$2 script=$3; shift 3; local t=$SECONDS
  py "$S/$script" "$REPO" "$BIB" "$S" "$DL" "$OUT" "$@" > "$LOG/$log" 2>&1; local rc=$?
  echo "$name exit=$rc s=$((SECONDS - t))" >> "$OUT/../exits.txt"
}
step fixture fixture.log t720_gate.py fixture
mv "$LOG/fixture.log" "$OUT/fixture.log"
step fixture_mutate fixture_mutate_plant.log t720_gate.py fixture --mutate=plant
mv "$LOG/fixture_mutate_plant.log" "$OUT/fixture_mutate_plant.log"
for item in 6 10; do for rd in ZL3b IT2a; do step "real_${item}_$rd" "real_${item}_$rd.log" t720_real.py real $item $rd; done; done
step calib6 calib6.log t720_gate.py calib6
step calib10 calib10.log t720_gate.py calib10
for rd in ZL3b IT2a; do for c in 1A 2B 3A 3B 5B A-1A; do step "g10_${rd}_$c" "g10_${rd}_$c.log" t720_gate.py g10 $rd $c; done; done
for m in gate score; do t=$SECONDS; py "$S/t720_report.py" "$OUT" $m > "$LOG/report_$m.log" 2>&1; echo "report_$m exit=$? s=$((SECONDS - t))" >> "$OUT/../exits.txt"; done
for i in 0 5 10; do step "diag6_$i" "diag6_$i.log" t720_diag6.py $i $((i + 5)); done
step ctrl10 ctrl10.log t720_ctrl10.py
t=$SECONDS; py "$S/t720_graph.py" "$OUT" > "$LOG/graph.log" 2>&1; echo "graph exit=$? s=$((SECONDS - t))" >> "$OUT/../exits.txt"
echo done >> "$OUT/../exits.txt"
