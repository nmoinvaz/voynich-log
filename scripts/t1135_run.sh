#!/bin/bash
# T1135: replay T387. Run from the worktree root: scripts/t1135_run.sh
R=results/t1135/replay
mkdir -p "$R"
SECONDS=0
nice -n 10 python3.14 -I -B scripts/t387_runon_rhyme.py "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" - dl/t1135 "$R/t387.md" >"$R/run.log" 2>&1
rc=$?
echo "exit $rc" >>"$R/run.log"
echo "t387_runon_rhyme.py exit $rc, $SECONDS s" | tee results/t1135/steps.log
