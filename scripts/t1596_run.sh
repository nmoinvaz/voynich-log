#!/bin/sh
# Run every T1596 step into OUT and print each exit code. The sample gate is expected to exit 1.
# Usage, from the worktree root: sh scripts/t1596_run.sh DL SCRATCH
set -u
dl=$1
py() {
    nice -n 10 python3.14 -I -B "$@"
    echo "exit $? $*" | sed "s|$dl|<dl>|g"
}
py scripts/t1596_hash.py . "$dl"
py scripts/t1596_sample.py . "$dl"
py scripts/t1596_census.py . "$dl" results/t1596
py scripts/t1596_near.py . "$dl" results/t1596
py scripts/t1596_replay.py . "$dl" results/t1596/replay
py scripts/t1596_checks.py . "$dl"
py scripts/t1596_effects.py . "$dl"
py scripts/t1596_html.py "$dl"
py scripts/t1596_readers.py "$dl"
py scripts/t1596_extra.py . "$dl"
nice -n 10 python3.14 -I -B scripts/t748_verify.py "$dl" > "$2/verify.md"
echo "exit $? scripts/t748_verify.py <dl>"
cmp "$2/verify.md" results/t748/early.md
echo "exit $? cmp verify.md results/t748/early.md"
