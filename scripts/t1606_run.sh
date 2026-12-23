#!/bin/sh
# Usage: t1606_run.sh pos|neg DL OUT_DIR HASHSEED LOG_DIR   (two processes, one per file)
stage=$1 dl=$2 out=$3 seed=$4 log=$5
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$out" "$log"
run() {
  env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s "$here/t1606_gate.py" "$dl" "$stage" "$1" "$out" \
    > "$out/${stage}_$1.txt" 2> "$log/${stage}_$1.progress"
}
run GC2a & a=$!
run ZL3b & b=$!
wait $a; ra=$?
wait $b; rb=$?
[ $ra -eq 0 ] || tail -5 "$log/${stage}_GC2a.progress"
[ $rb -eq 0 ] || tail -5 "$log/${stage}_ZL3b.progress"
cat "$out/${stage}_GC2a.txt" "$out/${stage}_ZL3b.txt"
echo "exit GC2a $ra ZL3b $rb"
[ $ra -eq 0 ] && [ $rb -eq 0 ]
