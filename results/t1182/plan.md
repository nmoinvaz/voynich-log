# T1182 plan: replay T777

Committed before any replay run. Runner voynich-macmini-i226-me, worktree at bf8d1eca.

## Commands, from the worktree root

```sh
scripts/t777_run.sh fixture results/t1182/replay
scripts/t777_run.sh gate results/t1182/replay      # ZL3b and IT2a, 2 processes, nice 10
scripts/t777_run.sh report results/t1182/replay
nice -n 10 uv run -q --no-project --python python3.14 --with numpy python -I -B scripts/t777_premise.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl > results/t1182/replay/premise.txt
nice -n 10 uv run -q --no-project --python python3.14 python -I -B scripts/t1182_graph.py > results/t1182/replay/graph.txt
```

Seeds and constants are in `t777_junction.py`: seed 777, 20 copies, 2,000 bootstrap draws.

## Patched copy

`scripts/t1182_graph.py` is `t777_graph.py` with one path changed: it reads and writes `results/t1182/replay/` instead of `results/t777/`. `t777_run.sh` already takes an output folder.

## Time

The fixture step took 0.40 s (load average 11). It runs one gate on 2,000 units. The two real gates have about 4,000 units each and two settings, so the whole replay should take a few minutes. No subset.

## What is compared

- `gate_ZL3b.json`, `gate_IT2a.json`, `t777.md`, `t777.svg`: byte for byte.
- Numbers in `results/t777/` (`README.md`, `plan.md`) and in the F869 row, including those rounded or derived by hand.
- `premise.txt`: T777 committed no output for the premise check, so its units and standard errors are compared with the gate's.

All of these are decisive. T777 has no drift values. No script calls the solver (solver source at 73d38a1c, not built).

Data: `ZL3b-n.txt` and `IT2a-n.txt` in `~/Source/voynich-research` (at 816e49d), as `t777_run.sh` sets them.
