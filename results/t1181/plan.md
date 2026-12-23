# T1181: replay of T758

Full replay, no subset. One process at `nice -n 10`, no multiprocessing pool in T758's code.

One small step timed first (load and margins 3.2 s; one planted copy of 2,000
draws 0.05 to 0.08 s). Expected total: under 10 minutes.

T758 calls no solver (last solver commit on this branch: 73d38a1c). Its
numbers use no drift, so hash-seed effects do not apply. Data: research checkout
at 816e49d8 and `~/Source/voynich-log/dl`.

## Commands, from the worktree root

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
R=results/t1181/replay
scripts/t758_run.sh reproduce
scripts/t758_run.sh gate > $R/gate.md
scripts/t758_run.sh score > $R/tables.md
scripts/t758_run.sh gate --mutate=order > $R/mutate_order.log 2>&1
scripts/t758_run.sh gate --mutate=edge > $R/mutate_edge.log 2>&1
scripts/t758_run.sh gate --mutate=seed > $R/mutate_seed.log 2>&1
python3 -s -B scripts/t1181_t758_graph.py
```

`scripts/t1181_t758_graph.py` is `t758_graph.py` with one line changed: it reads
and writes `results/t1181/replay` instead of `results/t758`. `score` checks its
gate against the committed `results/t758/gate.md`, which it only reads.

The three mutations should exit nonzero at their checks. Their tracebacks hold
file paths, so they are compared on the failing check and line, and committed
with home written as `~`.

## Compared

Every number in `results/t758` (README.md, gate.md, tables.md, plan.md where it
states results, t758.svg) and in the F849 row of findings.csv.
