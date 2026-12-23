#!/bin/bash
# usage: t1688_phase.sh PHASE DL   (one process: ZL3b, then IT2a only if ZL3b's gate passed)
set -u
cd "$(dirname "$0")/.." || exit 1
phase=$1
dl=$2
failed=0
for file in ZL3b IT2a; do
    py -3.10 -B -s scripts/t1688.py "$phase" "$file" "$dl"
    code=$?
    echo "$phase $file exit $code"
    [ $code -eq 0 ] || { failed=1; break; }
    case $phase in
        forecast) gate=forecast ;;
        control) gate=control ;;
        *) gate= ;;
    esac
    if [ -n "$gate" ] && ! grep -q '"pass": true' "results/t1688/${gate}_$file.json"; then
        echo "$phase $file gate missed: control-failed"
        failed=2
        break
    fi
done
exit $failed
