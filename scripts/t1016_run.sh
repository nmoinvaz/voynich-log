#!/bin/bash
# Replay the T383 scripts unchanged into results/t1016/replay (run from the worktree root).
set -u
R=$HOME/Source/voynich-research
D=$HOME/Source/voynich-log/dl
W=/private/tmp/claude-501/t1016/work
O=results/t1016/replay
mkdir -p "$W" "$O"
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
touch "$O/exits.txt"

run() { # script stdout-log args...
  local s=$1 log=$2; shift 2
  grep -q "^$s $log exit=0 " "$O/exits.txt" && return
  local t0=$SECONDS
  nice -n 10 uv run -q --no-project --with numpy python -I -B "scripts/$s.py" "$R" "$D/bible" "$W" "$D" "$@" > "$O/$log.log" 2>&1
  local rc=$?
  echo "$s $log exit=$rc seconds=$((SECONDS - t0))" | tee -a "$O/exits.txt"
  if [ $((SECONDS - last)) -ge 420 ]; then save "Save partial T1016 replay outputs"; fi
}
save() { git add "$O" && git commit -qm "$1" && git push -q origin runs/i619-t1016; last=$SECONDS; }
last=0

for t in ZL3b-n IT2a-n; do
  src=voynich_20261028/data/$t.txt
  run t383_context     "t383a_$t"         "$src" "$O/t383a_$t.md" "$O/t383a_$t.json"
  run t383_explore     "t383a_explore_$t" "$src" "$O/t383a_explore_$t.md"
  run t383_natural     "t383a_natural_$t" "$src" "$O/t383a_natural_$t.md"
  run t383_hands       "t383b_$t"         "$src" "$O/t383b_$t.md" "$O/t383b_$t.json"
  run t383_hands2      "t383b2_$t"        "$src" "$O/t383b2_$t.md"
  run t383_abbrev      "t383d_$t"         "$src" "$O/t383d_$t.md" "$O/t383d_$t.json"
  run t383_fingerprint "t383d2_$t"        "$src" "$O/t383d2_$t.md"
  run t383_profile     "t383e_$t"         "$src" "$O/t383e_$t.md"
done
run t383_rare t383c "$O/t383c_ZL3b-n.md"
save "Add T1016 replay outputs"
echo ALLDONE
