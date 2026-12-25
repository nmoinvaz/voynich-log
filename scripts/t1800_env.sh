# Shared settings of the T1800 run scripts; source from the worktree root.
export VOYNICH_ORDER=5 VOYNICH_INIT_NOISE=0.001 PYTHONHASHSEED=0
export VOYNICH_ANNEAL="$PWD/solver_obj/target/release/anneal_obj"
export T1800_REF="$PWD/solver_obj/target/t844ref/release/anneal_t844"
ARGS=("$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" "$PWD/results/t1800" "$HOME/Source/voynich-log/dl")
check() { nice -n 10 python3.14 -B -s scripts/t1800_check.py "${ARGS[@]}" "$@"; }
