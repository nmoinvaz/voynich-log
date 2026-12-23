#!/bin/bash
# t989_dh170.sh W D R B [time]: identity check of the checkout's solver against solver at 71c3a35b on this machine.
# W = checkout (branch runs/i592-t989 at the commit under test), D = dl directory (has bible/), R = voynich-research checkout,
# B = empty or reused scratch directory (needs ~300 MB). PY = python3.14 with numpy (default: python3). Prints sums comparison.
set -eu
W=$1; D=$2; R=$3; B=$4; PY=${PY:-python3}; mkdir -p "$B/bin" "$B/basesrc"
git -C "$W" archive 71c3a35b solver | tar -x -C "$B/basesrc"
(cd "$B/basesrc/solver" && cargo build --release -q) && cp "$B/basesrc/solver/target/release/anneal" "$B/bin/base"
(cd "$W/solver" && cargo build --release -q) && cp "$W/solver/target/release/anneal" "$B/bin/new"
{ sha256sum "$B/bin/base" "$B/bin/new" || shasum -a 256 "$B/bin/base" "$B/bin/new"; } 2>/dev/null; git -C "$W" log -1 --format='commit %H'
export OMP_NUM_THREADS=1 PYTHONHASHSEED=0
cd "$R"
for p in p1 p2 p3; do
    [ -f "$B/$p.in" ] || { [ $p = p3 ] && o=3 || o=5; VOYNICH_ORDER=$o nice -n 10 $PY -P -s -B "$W/scripts/t989_capture.py" . "$D/bible" "$W/scripts" "$D" "$B" $p; }
done
$PY -B "$W/scripts/t989_bench.py" ident "$B/bin/base" "$B" "$B/id_base" > /dev/null
$PY -B "$W/scripts/t989_bench.py" ident "$B/bin/new" "$B" "$B/id_new" > /dev/null
$PY -B "$W/scripts/t989_bench.py" same "$B/id_base/sums.txt" "$B/id_new/sums.txt"
cp "$B/id_new/sums.txt" "$B/sums_$(hostname -s).txt"; uname -srm; nproc
[ "${5:-}" = time ] && $PY -B "$W/scripts/t989_bench.py" time "$B/bin/base" "$B/bin/new" "$B" "$B/time"
exit 0
