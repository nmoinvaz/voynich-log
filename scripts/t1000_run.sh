#!/bin/bash
# Replays T389's panel, driver and report unchanged, into results/t1000/replay. Commits every 10 minutes.
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
R=$HOME/Source/voynich-research; D=$HOME/Source/voynich-log/dl; B=$D/bible
O=results/t1000/replay; mkdir -p "$O"
save() { git add results/t1000 && git commit -qm "$1" && git push -q origin runs/i603-t1000; }
step() { # NAME SCRIPT ARGS...
  local name=$1; shift
  nice -n 10 uv run -q --no-project --with numpy python -I -B "$@" > "$O/$name.log" 2>&1 &
  local pid=$!
  while kill -0 $pid 2>/dev/null; do
    gtimeout 600 gtail --pid=$pid -f /dev/null || save "Add partial T1000 replay of $name"
  done
  wait $pid; echo "$name exit $?" >> "$O/steps.log"
  save "Add T1000 replay of $name"
}
panel() { step "$1" scripts/t389_panel.py "$R" "$B" scripts "$D" "$O/$1.jsonl" "$2" all "$3"; }
panel stage1_a 1 "Voynich,Voynich shuffled,Latin Bible,Pliny"
panel stage2_a 2 "Dante,Timm (own lines)"
panel stage2_b 2 "Regimen,Hymns,Gibberish"
step explore scripts/t389_explore.py "$R" "$B" scripts "$D" "$O/explore.jsonl"
panel stage1_b 1 "Dioscorides,Apicius,Sworn Book,Chant,Timm (re-cut),Naibbe,Mantua 1401,Tranchedino"
step report scripts/t389_report.py "$O" "$O"/stage1_a.jsonl "$O"/stage1_b.jsonl "$O"/stage2_a.jsonl "$O"/stage2_b.jsonl
