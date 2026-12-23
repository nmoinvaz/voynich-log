#!/bin/bash
# T1254: replay T494 as results/t1254/plan.md states. usage: scripts/t1254_run.sh  (from the worktree root)
set -u
root=$PWD
od=$root/results/t1254/replay
mkdir -p "$od"
run() { # run NAME SCRIPT ARGS...
    local name=$1 script=$2 rc; shift 2
    local start=$SECONDS
    nice -n 10 uv run -q --no-project --with numpy python -I -B -u "$root/scripts/$script" \
        "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" "$root/scripts" "$HOME/Source/voynich-log/dl" \
        "$od" 2 "$@" > "$od/$name.log" 2>&1
    rc=$?
    echo "$name exit $rc wall $((SECONDS - start)) s" >> "$od/exits.txt"
    [ $rc -eq 0 ] || exit $rc
}
run control t494_split_tolerance.py control
run measure t494_split_tolerance.py measure
run grid_none t494_split_tolerance.py grid none
for kind in count shift mix; do
    for ly in A B; do run "grid_${kind}_${ly}" t1254_subset.py full "$kind" "$ly"; done
done
for kind in count shift mix; do
    for ly in A B; do run "grid_${kind}_${ly}_draw0" t1254_subset.py draw0 "$kind" "$ly"; done
done
echo finished > "$od/chain.done"
