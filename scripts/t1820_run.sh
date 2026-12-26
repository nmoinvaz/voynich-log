#!/bin/sh
# T1820's run, step by step: t1820_run.sh STEP SCRATCH, where SCRATCH is a directory outside the repo.
set -eu
W=$(cd "$(dirname "$0")/.." && pwd)
DL=$HOME/Source/voynich-log/dl
REPO=$HOME/Source/voynich-research
JAVA=${JAVA:-/opt/homebrew/opt/openjdk/bin/java}
D=$DL/t1820_window
TIMM=$D/timm/long/generate/generated_text.txt
S=$2
export CARGO_TARGET_DIR="$S/target"
py() { nice -n 10 python3.14 -B -s "$@"; }
window() { py "$W/scripts/t1820_window.py" "$@" --repo "$REPO" --dl "$DL" --timm "$TIMM"; }
positive() { PYTHONHASHSEED=0 py "$W/scripts/t1820_checks.py" positive "$REPO" "$DL" "$JAVA" "$1"; }
dry() { PYTHONHASHSEED=0 window dry --gibbs1 "$S/target/release/gibbs_t1801" --gibbs2 "$S/target/release/gibbs_t1818"; }

case $1 in
binaries)
    for c in gibbs_t1801 gibbs_t1818; do
        nice -n 10 cargo build -q --release -j2 --locked --manifest-path "$W/$c/Cargo.toml"
    done ;;
timm) py "$W/scripts/t1820_timm.py" "$DL" "$JAVA" "$D/timm/long" 2400 ;;
positive) positive "$S/positive" ;;
dry) dry ;;
roundtrip) py "$W/scripts/t1820_roundtrip.py" "$DL" ;;
negative) py "$W/scripts/t1820_checks.py" negative "$DL" ;;
run-check) py "$W/scripts/t1820_runcheck.py" "$DL" "$S" "$S/target/release/gibbs_t1801" "$S/target/release/gibbs_t1818" ;;
window)
    PYTHONHASHSEED=0 window controls
    PYTHONHASHSEED=0 window texts
    PYTHONHASHSEED=0 window jobs ;;
again-window)  # a second build, and the other hash seeds, against results/t1820
    PYTHONHASHSEED=0 window controls --data "$D/again"
    for k in 1 2 3 4; do
        PYTHONHASHSEED=$k window texts --data "$D/again"
        PYTHONHASHSEED=$k window jobs --data "$D/again" --results "$S/again"
        for f in jobs.csv reserved.csv problems.sha256; do
            cmp "$S/again/$f" "$W/results/t1820/$f"
        done
        echo "build under PYTHONHASHSEED=$k: identical"
    done ;;
again-checks)  # every check once more, against the committed values
    positive "$S/positive-again"
    dry
    py "$W/scripts/t1820_roundtrip.py" "$DL"
    for k in 0 1 2 3 4; do
        PYTHONHASHSEED=$k py "$W/scripts/t1820_checks.py" negative "$DL"
        git -C "$W" diff --exit-code --stat -- results/t1820/positive.json results/t1820/negative.json results/t1820/dry.csv results/t1820/roundtrip.json
        echo "checks under PYTHONHASHSEED=$k: identical"
    done ;;
*) echo "unknown step $1" >&2; exit 2 ;;
esac
