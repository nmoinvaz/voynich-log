#!/bin/sh
# t691_run.sh R D OUT PHASE: runs every part of one phase, 4 processes at nice 10. R is voynich-research, D is dl/.
R=$1; D=$2; OUT=$3; PH=$4
S=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT"
jobs() {
  for rd in ZL3b IT2a; do
    if [ "$PH" = gate ]; then
      for g in 1 2 3; do echo "$rd 4 $g 0:10"; echo "$rd 4 $g 10:20"; done
      echo "$rd 4 5,A-1 0:20"
      echo "$rd 5 1,2,3,5,A-1 0:20"
    else
      for g in 1 2 3 5 A-1; do echo "$rd 4 $g 0:20"; done
      echo "$rd 5 1,2,3,5,A-1 0:20"
    fi
  done
}
jobs | xargs -P 4 -L 1 sh -c 'cd "$0" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --with numpy python -I -B -u "$1/t691_hands.py" . "$2/bible" "$1" "$2" "$3" "$4" "$5" "$6" "$7" "$8" > "$3/$4-$5-$6-$(echo $7 | tr , _)-$8.log" 2>&1' "$R" "$S" "$D" "$OUT" "$PH"
