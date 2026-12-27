#!/bin/bash
# Times one full-budget job of each kind: t473_smoke.sh OUT
W=$(git rev-parse --show-toplevel)
export VOYNICH_ANNEAL=$W/solver/target/release/anneal VOYNICH_ANNEAL_T473=$W/solver_t473/target/release/anneal VOYNICH_ORDER=5 VOYNICH_INIT_NOISE=0.001
cd ~/Source/voynich-research
python3.14 -B -c "
import sys, time
sys.argv = ['x', '.', '$HOME/Source/voynich-log/dl/bible', 'w', '$HOME/Source/voynich-log/dl']
sys.path.insert(0, '$W/scripts')
from pathlib import Path
import t473_run as R
H = R.H
H.ARGS = (Path('.').resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve()); R.C.ARGS = R.O.ARGS = H.ARGS
R.S.MOVES, R.S.RESTARTS = 1_000_000, 128
for name, fn, spec in (('gate part1', R.gate_job, ('split-merge', 4, 0)), ('gate part2', R.gate_job, ('shared', 0, 0)), ('voynich part1', R.vjob, (1, 'all4', 'voynich', 'Latin', 'B')), ('voynich part2', R.vjob, (2, 'tv', 'voynich', 'Latin', 'B'))):
    t = time.time(); r = fn(spec); print(name, round(time.time() - t), 's', {k: v for k, v in r.items() if k in ('acc', 'shared_acc', 'base_shared_acc', 'gain', 'tw')}, flush=True)
"
