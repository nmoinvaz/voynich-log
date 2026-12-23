#!/bin/sh
# Usage: t1632_run.sh pos|neg|score DL OUTDIR LOGDIR HASHSEED
# One process per transcription, 2 at once.
mode=$1 dl=$2 out=$3 logs=$4 seed=$5
here=$(dirname "$0")
mkdir -p "$out" "$logs"
env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s "$here/t1632_score.py" "$mode" "$dl" "$out" GC2a > "$logs/${mode}_GC2a_$seed.log" 2>&1 &
a=$!
env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s "$here/t1632_score.py" "$mode" "$dl" "$out" ZL3b > "$logs/${mode}_ZL3b_$seed.log" 2>&1 &
b=$!
wait $a; ea=$?
wait $b; eb=$?
echo "$mode seed $seed: GC2a exit $ea, ZL3b exit $eb"
[ $ea -eq 0 ] && [ $eb -eq 0 ]
