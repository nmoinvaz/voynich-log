# T1120 · Replay of T713

Written before any replayed estimate. Full replay, no subset.

## Inputs

- Worktree of origin/main at 21334af5, branch `runs/i723-t1120`. Last solver commit 73d38a1c; no solver is used.
- Data: `~/Source/voynich-log/dl` and `~/Source/voynich-research`.
- Python 3.14.7 with NumPy 2.5.5 from uv (the old command used another venv with the same Python).
- One process, one thread, nice 10. The scripts use no multiprocessing pool.

## Commands

From the worktree root, with `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1`
and `run="nice -n 10 uv run -q --no-project --with numpy python -I -B"`.

```sh
$run scripts/t713_splits.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl > results/t1120/replay/tables.md
cmp results/t713/tables.md results/t1120/replay/tables.md
$run scripts/t1120_t713_graph.py
# plus the splits command with --mutate=cut, pair, zero, pages and tables; each must exit nonzero
```

`t713_splits.py` runs unchanged. It makes and removes its own temporary folder under `results/t713/`
and writes nothing else there. `t1120_t713_graph.py` differs from `t713_graph.py` only in its
input and output folder.

## Run time

The smallest real step, `t709_spaces.py --controls`, took 34 s CPU and 173 s wall at load about 110.
The full run adds the 2,000-draw estimates. Expected under 1 hour of one process; cap 2 hours wall.

## Comparison

Every number in `results/t713/tables.md` and `README.md` and in findings row F803.
Verdict by the issue's rule.
