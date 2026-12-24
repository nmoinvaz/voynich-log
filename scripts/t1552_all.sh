#!/bin/bash
# Usage: t1552_all.sh WORK PYTHON REPO DL    (from the repository root; WORK is an empty directory)
# Builds WORK/committed and WORK/signs and runs every task's committed scripts in both.
# In signs/ each upstream output replaces the committed table that the next task checks against.
set -u
S=$1 PY=$2 REPO=$3 DL=$4
W=$(cd "$(dirname "$0")/.." && pwd)
for t in committed signs; do
    mkdir -p "$S/$t" "$S/log/$t" "$S/cache_$t" "$S/lib_$t"
    cp -R "$W/scripts" "$W/results" "$W/findings.csv" "$W/tasks.csv" "$S/$t/"
    git -C "$S/$t" init -q
    git -C "$S/$t" add results/t665/plan.md
    git -C "$S/$t" commit -qm scratch
done
cp "$W/scripts/t1552_ordinary.py" "$S/signs/scripts/t641_ordinary.py"
# T652's later-line total is written into two T929 checks: 84,556 as committed, 84,550 with signs kept.
for f in t929_gate.py t929_score.py; do
    sed 's/84556/84550/' "$W/scripts/$f" >"$S/signs/scripts/$f"
done

run() { "$W/scripts/t1552_run.sh" "$S" "$PY" "$REPO" "$DL" "$@"; }
std() { local tree=$1 name=$2 script=$3; shift 3; run "$tree" "$name" 0 "$script" @repo @dl/bible scripts @dl "$@"; }
# keep TREE NAME PATH: in signs/, make this run's output the table later tasks read
keep() { if [ "$1" = signs ]; then cp "$S/log/signs/$2.out" "$S/signs/results/$3"; fi; }
both() { local t; for t in committed signs; do std "$t" "$@"; done; }

for t in committed signs; do
    std $t t641 t641_ordinary.py; keep $t t641 t641/t641.md
    std $t t652_screen t652_power.py; keep $t t652_screen t652/candidates.md
    std $t t652_observe t652_power.py --observe; keep $t t652_observe t652/t652.md
    std $t t652_verify t652_verify.py
    std $t t663 t663_length.py; keep $t t663 t663/tables.md
    std $t t667 t667_length.py; keep $t t667 t667/tables.md
    std $t t687 t687_slope.py; keep $t t687 t687/tables.md
    std $t t688_gate t688_slope.py --gate
    if [ $t = signs ]; then
        "$PY" - "$S/signs/results/t688/plan.md" "$S/log/signs/t688_gate.out" <<'PYEOF'
import sys
from pathlib import Path
plan, gate = Path(sys.argv[1]), Path(sys.argv[2]).read_text()
text = plan.read_text()
plan.write_text(text[:text.rindex(gate.strip().splitlines()[0])] + gate)
PYEOF
    fi
    std $t t688 t688_slope.py
    std $t t704 t704_first.py
done

for t in committed signs; do
    std $t t665_load_blind t665_load.py "$S/cache_$t/blind.json" --blind
    std $t t665_load_obs t665_load.py "$S/cache_$t/observed.json"
done
std committed t665_voynich t665_pairs.py --voynich
# The other manuscripts read the same opening letters under both splitters.
for k in F1 B2 B3 H1 H2 H3 H4 H5 H7 H9 H11 H12 H13; do
    for t in committed signs; do std $t t665_gate_$k t665_pairs.py "$S/cache_$t" --gate $k; done
done
both t665_list t665_pairs.py --list
for k in F1 H1 H3 H4 H5 H7 H11 H12 H13; do
    for t in committed signs; do std $t t665_obs_$k t665_pairs.py "$S/cache_$t" --observe $k; done
done
both t665_summary t665_pairs.py --summary

for k in F1 H1 H3 H4 H5 H7 H11 H12 H13; do both t698_gate_$k t698_pairs.py gate $k; done
both t698_freeze t698_pairs.py freeze
cp "$S/log/signs/t698_freeze.out" "$S/signs/results/t698/gate.md"
both t698_report t698_pairs.py report

for s in gate score; do std committed t929_$s t929_$s.py --verify; std signs t929_$s t929_$s.py; done
for s in gate score; do std committed t931_$s t931_$s.py --verify; std signs t931_$s t931_$s.py; done
# t938_run.py reads Bibles from DL/bible-corpus/bibles.
mkdir -p "$S/dl938/bible-corpus"
ln -s "$DL/bible" "$S/dl938/bible-corpus/bibles"
ln -s "$DL/ivtff" "$S/dl938/ivtff"
for s in gate score beside; do
    for t in committed signs; do run $t t938_$s 0 t938_run.py "$S/dl938" @repo @dl @tree/results/t938 $s; done
done
for t in committed signs; do
    for s in natural "gates 0" "gates 1" "gates 2" "gates 3" merge score beside; do
        run $t "t953_${s// /_}" 0 t953_fill.py @repo @dl @tree/results/t953 @dl $s
    done
done
# T974 globs DL/bible/*.xml; keep the 19 Bibles its hash list names.
mkdir -p "$S/dl974/bible"
ln -s "$DL/pliny" "$S/dl974/pliny"
awk '$2 ~ /^bible\//{print $2}' "$W/results/t974/natural_hashes.txt" |
    while read -r f; do ln -s "$DL/$f" "$S/dl974/$f"; done
for t in committed signs; do
    for s in "natural 0" "natural 1" "natural 2" "natural 3" "gates 0" "gates 1" "gates 2" "gates 3" merge score beside; do
        run $t "t974_${s// /_}" 0 t974_zipfshape.py @repo "$S/dl974" @tree/results/t974 @dl $s
    done
done
for t in committed signs; do
    for m in counts run; do run $t t942_$m 0 t942_medieval.py @repo @dl @tree/results/t942 @dl $m; done
done
for t in committed signs; do
    clang++ -O3 -std=c++17 -dynamiclib "$S/$t/scripts/t694_batch.cpp" -o "$S/lib_$t/t694.dylib"
    std $t t694_reference t694_echo.py reference
    std $t t694_plant t694_echo.py plant; keep $t t694_plant t694/plant.txt
    std $t t694_gate t694_echo.py gate "$S/lib_$t/t694.dylib"; keep $t t694_gate t694/trials.md
    std $t t694_freeze t694_echo.py freeze; keep $t t694_freeze t694/gate.md
    std $t t694_score t694_echo.py score; keep $t t694_score t694/tables.md
    std $t t694_match t694_match.py match "$S/lib_$t/t694.dylib"; keep $t t694_match t694/matched.md
    std $t t694_summary t694_summary.py
done
# T716: ordinary values beside its verdict
both t716_observed t716_observed.py
both t716_permute t716_permute.py
