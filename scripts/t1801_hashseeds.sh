#!/bin/bash
# T1801: build the problem files under PYTHONHASHSEED 0 to 4 and compare their digests.
set -eu
cd "$(dirname "$0")/.."
again=${TMPDIR:-/tmp}/t1801_hashseeds
for k in 0 1 2 3 4; do
    PYTHONHASHSEED=$k scripts/t1801_run.sh build "$again/$k" >/dev/null
    cmp "$again/0/log/build.log" "$again/$k/log/build.log"
done
cp "$again/0/log/build.log" results/t1801/problems.json
echo "problem files identical under PYTHONHASHSEED 0 to 4"
