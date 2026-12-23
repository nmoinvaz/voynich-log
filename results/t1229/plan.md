# T1229 plan: replay T775

Written before any replay run. Worktree of origin/main at 3fd51b71. Data: the research checkout at
816e49d8 (`voynich_20261028/data` last changed at 57be53be). Python 3.14 with numpy, one process at
a time, nice 10. No solver is called and no script imports t156_161.py.

## Commands

`timeout 900 scripts/t1229_run.sh`, which runs

- `t775_q.py ... fixture`, then the same with each of the eight `--mutate` names, which must fail
- `gate ZL3b`, `gate IT2a`, `score ZL3b`, `score IT2a`, `report`, into `results/t1229/replay/`
- the graph script, from a copy

`t775_q.py` is unchanged, with its own seed (775). Changes to the way it is called:

- `scripts/t775_run.sh` starts the two readings in parallel; `scripts/t1229_run.sh` runs them in turn.
- `scripts/t1229_t775_graph.py` is `scripts/t775_graph.py` with `results/t775` replaced by
  `results/t1229/replay`.
- `notes.md` is copied from `results/t775/` because the report appends it.
- `uv run` gets `--no-project`.

## Run time

Fixture 0.8 s. Loading ZL3b 0.6 s and one comparison 1.0 s (values not printed). Expected total
under 3 minutes, so the full replay runs; no subset.

## What is compared

The five outputs in `results/t775/` (two gate files, two score files, `t775.md`) and `t775.svg`
byte for byte; every number in `results/t775/README.md` and F867; the numbers in `notes.md` against
the replayed files. The separate parser named under Checks is not committed, so it is not replayed.
