# T1170 · Replay of T697

Plan written before any T697 score on this replay. Full scope, no subset.

## Commands

`DL` is a scratch folder: a symlink for each entry of `~/Source/voynich-log/dl`, plus
copies of `t641_*` and `t652_*`. Those sources are no longer in the main `dl`. The
copies came from another session's scratch folder. T697's chain checks them against
`results/t641/SHA256SUMS` and `results/t652/SHA256SUMS` before reading them.

```sh
scripts/t1170_run.sh DL
```

It runs, from the worktree root, at `nice -n 10`, one process at a time, with
`PY = uv run -q --no-project --with numpy python` (Python 3.14.10, NumPy 2.5.5):

| Step | Command | Output |
|---|---|---|
| Report | `PY -I -B scripts/t697_second.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts DL` | `replay/tables.md` |
| Second process | the same | `replay/tables2.md` |
| Six faults | the same with `--mutate=minimum\|retain\|mean\|touch\|tables\|baseline` | exit codes, last error line |
| Graph | `PY -I -B scripts/t1170_graph_patched.py` | `replay/t697.svg` |

## Changes to old files

None to old scripts. `scripts/t1170_graph_patched.py` is `scripts/t697_graph.py` with
its folder changed from `results/t697` to `results/t1170/replay` by `sed`, so the
replay never writes over T697. The original interpreter
(`~/Source/negative-mass/.venv`) does not exist on this machine.

## Expected time

Loading the 27 samples took 1.9 s and one 2,000-draw page interval on the largest
sample (7,003 lines) took 0.057 s. About 670 intervals and 4,600 line shuffles per
report give an estimate under 2 min per report and under 15 min in all.

## Comparisons and verdict

- `replay/tables.md` and `replay/tables2.md` against `results/t697/tables.md`, by `cmp`.
- The graph against `results/t697/t697.svg`, by `cmp`, then with the host line removed.
- Every number in `results/t697/README.md`, F778 and F778's control column, rebuilt
  from the replayed tables.
- Six faults must each exit nonzero.

Supported if every decisive number reproduces exactly. Refuted if one differs.
Undecided if a script cannot run. T697 reports no drift value, so no number is
excluded for hash-seed reasons. The solver is not called.
