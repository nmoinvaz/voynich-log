#!/bin/bash
# runs T771's phases into results/t1227/replay, one process at a time
cd "$(dirname "$0")/.." || exit 1
run=scripts/t1227_t771_run.sh
out=results/t1227/replay
phase() {
    bash $run "$@"
    local tag="$1${2:+_$2}${3:+_$3}"
    echo "$(tail -1 "$out/done.$tag.txt")"
}
phase fixture
for m in exactonly flip noindel plantswap swap thr15; do phase fixture --mutate=$m; done
phase repro
phase count
for r in ZL3b IT2a; do phase gate $r; done
for r in ZL3b IT2a; do phase score $r; done
phase report
nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -I -B scripts/t1227_t771_graph.py > $out/graph.log 2>&1
echo "graph exit $? $(date +%T)"
