# T1179 · Replay plan for T749

[Issue 782](https://github.com/nmoinvaz/voynich-log/issues/782). Written before any replay output.

## Run time

One loading of both readings took 1.5 s and one synthetic trial 0.08 s on the
loaded coordinator Mac. The whole replay should take under 5 minutes, so no
subset is declared. Everything in `results/t749` and F842 is in scope.

## Commands

From the worktree root, one process at a time, `nice -n 10`, one BLAS thread,
`uv run -q --no-project --with numpy python -I -B` (the old run used a venv
interpreter; the only third-party import is NumPy).

```sh
py scripts/t749_gaps.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts \
   ~/Source/voynich-log/dl --control          > results/t1179/replay/control.md
py scripts/t749_gaps.py (same arguments)      > results/t1179/replay/tables.md
py scripts/t1179_t749_graph.py
py scripts/t749_gaps.py (same) --control --mutate=mass|odds|page|edge|chain|local
```

`t1179_t749_graph.py` is a copy of `t749_graph.py` with only its root changed to
`results/t1179/replay`, so that nothing under `results/t749` is written.
The six mutations must each exit nonzero at their own check.
Seeds are the script's own: Random(749) and Random(1749).

No multiprocessing pool is started and no solver is called. The scripts do not
use `t156_161.js()`, so hash seed does not enter.

## Rule

Supported if every number in scope reproduces or files are byte-identical.
Refuted if a decisive number differs. Undecided if a script cannot run.
