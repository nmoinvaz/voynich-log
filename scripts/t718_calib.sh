#!/bin/sh
# t718_calib.sh R D OUT READING ITEM LANG: search, then up to 3 check rounds, one process at a time under nice 10. R is voynich-research, D is dl/.
R=$1; D=$2; OUT=$3; RD=$4; IT=$5; LG=$6
S=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT/logs"
run() { (cd "$R" && nice -n 10 uv run -q --no-project --with numpy python -I -B "$S/t718_calib.py" . "$D/bible" "$S" "$D" "$OUT" "$1" "$RD" "$IT" "$LG"); }
F="$OUT/calib_${RD}_${IT}_${LG}.json"
[ -f "$F" ] || run search
for i in 1 2 3; do
  [ "$(jq -r .ok "$F")" = null ] && run check
done
echo "$RD $IT $LG ok=$(jq -r .ok "$F") q=$(jq -r .q "$F") $(date +%T)" >> "$OUT/done_calib.txt"
