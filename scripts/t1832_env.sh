# Shared settings of the T1832 run scripts; source from the worktree root.
# T1832_CIPHERS is a folder outside the repo for the cipher files.
export VOYNICH_ORDER=5 VOYNICH_INIT_NOISE=0.001 PYTHONHASHSEED=0
export VOYNICH_ANNEAL="$PWD/solver_obj/target/release/anneal_obj"
: "${T1832_CIPHERS:?}"
REPO="$HOME/Source/voynich-research" BIB="$HOME/Source/voynich-log/dl/bible" DL="$HOME/Source/voynich-log/dl"

prep() {
    nice -n 10 python3.14 -B -s scripts/t1832_prep.py "$REPO" "$BIB" "$DL" "$T1832_CIPHERS"
}

run() {
    local out=$1
    shift
    nice -n 10 python3.14 -B -s scripts/t1832_run.py "$REPO" "$BIB" "$T1832_CIPHERS" "$DL" "$out" "$@"
}
