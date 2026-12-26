# Shared settings of the T1807 run scripts; source from the worktree root.
export VOYNICH_ORDER=5 VOYNICH_INIT_NOISE=0.001 PYTHONHASHSEED=0
export VOYNICH_ANNEAL="$PWD/solver_obj/target/release/anneal_obj"
run() {
    local out=$1
    shift
    nice -n 10 python3.14 -B -s scripts/t1807_run.py "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" \
        "$out" "$HOME/Source/voynich-log/dl" "$out" "$@"
}
