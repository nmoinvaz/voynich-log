#!/bin/sh
# usage: t1583_run.sh MODE SEED OUTDIR NAME...
W=$(cd "$(dirname "$0")/.." && pwd)
mode=$1; seed=$2; out=$3; shift 3
R="$HOME/Source/voynich-research"; DL="$HOME/Source/voynich-log/dl"; B="$DL/bible"; S="$W/scripts"
scratch=${T1583_SCRATCH:?}
mkdir -p "$out" "$scratch/err" "$scratch/t363-$mode-$seed"
run() {
    env PYTHONHASHSEED="$seed" T1583_CACHE="$scratch" nice -n 10 python3.14 -B -s "$S/t1583_run.py" "$mode" "$@"
}
for n in "$@"; do
    start=$(date +%s)
    case $n in
        t086|t127|t156|t201|t365|t123)
            case $n in
                t086) f=t086_087_line_shape ;; t127) f=t127_129_092 ;; t156) f=t156_161 ;;
                t201) f=t201_205 ;; t365) f=t365_paragraph_formulas ;; t123) f=t123_126 ;;
            esac
            run "$S/$f.py" "$R" "$B" "$S" "$DL" > "$out/$n.md" ;;
        t294) run "$S/t294_catchwords.py" "$R" > "$out/$n.md" ;;
        t363) run "$S/t363_cribs.py" "$R" "$B" "$S" "$DL" "$scratch/t363-$mode-$seed" 1 screen > "$out/$n.md" ;;
        t373) run "$S/t373_herbal_names.py" "$R" "$B" "$S" "$DL" "$out/$n.md" > /dev/null ;;
        t413f) run "$S/t413f_head_decline.py" "$R" "$B" "$S" "$DL" "$out/$n.md" > /dev/null ;;
        t386_*)
            name=${n%@*}; src=ZL3b-n.txt
            case $n in *@it) src=IT2a-n.txt ;; esac
            run "$S/$name.py" "$R" "$B" "$S" "$DL" "$src" "$out/$n.md" > /dev/null ;;
    esac 2> "$scratch/err/$mode-$seed-$n.txt"
    rc=$?
    echo "$mode seed=$seed $n exit=$rc seconds=$(( $(date +%s) - start ))"
done
