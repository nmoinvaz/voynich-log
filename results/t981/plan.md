# T981 plan: replay T402

Committed before any replay run.

## Command

From the worktree root, `scripts/t402_end_lock.py` unchanged, with the arguments of its usage line
(`REPO BIBLES WORK DL OUT.md`; WORK is read by an imported module but not written by this script).
Its seeds are fixed in the script (SEED = 402).

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
nice -n 10 gtimeout 1800 uv run -q --no-project --with numpy python -I -B -u \
  scripts/t402_end_lock.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible \
  results/t981/work ~/Source/voynich-log/dl results/t981/replay/t402.md \
  > results/t981/replay/run.log 2> results/t981/replay/err.log
```

## Time

One step measured (Latin Bible: read, normalize, 200 windows): 1.9 s. About 100 translations
gives 3 to 5 minutes. Full replay, no subset. Cap 30 minutes. One process, no worker pool.

## Compared

Every number in `results/t402/t402.md` and the findings row F426, plus a byte comparison of the
output with `results/t402/t402.md`.
