#!/bin/sh
# T1831: collects every sprite's finished runs into dl/t1828_runs/.
cd "$(dirname "$0")/.." || exit 1
: "${SPRITE_RSH:?set SPRITE_RSH to the sprite rsync shell}"
export SPRITE_RSH
status=0
for i in 1 2 3 4; do
    nice -n 10 sh scripts/t1828_collect.sh "voynich-sprite$i" || status=1
done
exit $status
