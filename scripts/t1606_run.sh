#!/bin/sh
# Usage: t1606_run.sh pos|neg|score DL OUT_DIR HASHSEED   (two processes, one per file)
stage=$1 dl=$2 out=$3 seed=$4
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$out"
run() {
  if [ "$stage" = score ]; then
    env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s "$here/t1606_score.py" "$dl" "$1" "$out"
  else
    env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s "$here/t1606_gate.py" "$dl" "$stage" "$1" "$out"
  fi > "$out/${stage}_$1.txt" 2> "$out/${stage}_$1.progress"
}
run GC2a & a=$!
run ZL3b & b=$!
wait $a; ra=$?
wait $b; rb=$?
mkdir -p "$out/progress"
mv "$out/${stage}_GC2a.progress" "$out/${stage}_ZL3b.progress" "$out/progress/"
cat "$out/${stage}_GC2a.txt" "$out/${stage}_ZL3b.txt"
echo "exit GC2a $ra ZL3b $rb"
[ $ra -eq 0 ] && [ $rb -eq 0 ]
