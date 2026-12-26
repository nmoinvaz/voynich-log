#!/bin/bash
# T1821 part B driver. Usage: t1821_b_run.sh WORK build|controls|degrade|solve|report
set -eu
cd "$(dirname "$0")/.."
work=$1
phase=$2
deg=results/t1821/degrade
dec=results/t1821/decoy
log=$deg/log
mkdir -p "$work" "$deg" "$dec" "$log"
decoy() { nice -n 10 python3.14 -B -s scripts/t1821_decoy.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible "$work" ~/Source/voynich-log/dl "$dec" "$1"; }
degrade() { nice -n 10 python3.14 -B -s scripts/t1821_degrade.py ~/Source/voynich-log/dl/bible/Latin.xml "$deg" "$@"; }
note() { echo "t1821_b_run.sh $phase: exit $1" >>"$log/exits.txt"; }
trap 'note $?' EXIT
case $phase in
build) (cd gibbs_t1801 && CARGO_TARGET_DIR="$work/target" CARGO_BUILD_JOBS=2 nice -n 10 cargo build --release --quiet) ;;
controls)
    scripts/t1821_b_timm.sh "$work"
    degrade controls >"$log/controls.log"
    decoy replay >"$log/replay.log" 2>&1 ;;
degrade)
    for arm in clean noisy; do git show "55751638:results/t1810/states/$arm.txt" >"$work/t1810_$arm.txt"; done
    degrade run "T1801 clean seed 5=results/t1801/round2/states/blind_seed5.txt" \
        "T1810 clean=$work/t1810_clean.txt" "T1810 noisy=$work/t1810_noisy.txt" >"$log/degrade.log" ;;
solve) decoy solve >>"$log/solve.log" ;;
report) decoy report >"$log/report.log" ;;
*) exit 2 ;;
esac
