# T994 plan: replay of T404 (F428)

Written before any replay run.

## Command

One script, run unchanged from the worktree root. Seed 404 and 1000 draws are fixed inside it.

```sh
nice -n 10 gtimeout 600 uv run -q --no-project --with numpy python -I -B scripts/t404_split_words.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible "$WORK" ~/Source/voynich-log/dl \
  results/t994/replay/t404.md > results/t994/replay/run.log 2> results/t994/replay/err.log
```

`$WORK` is an empty scratch folder. numpy is loaded because imported modules need it. The script has no multiprocessing pool.

## Time

Import, one load and one 1000-draw `test()` on ZL took 2.2 s (no score printed). Eight `test()` calls are about 17 s.
The full replay is well under 1 hour, so there is no subset.

## Compare

- `results/t404/t404.md`, `run.log` (apart from a trailing `exit 0` line) and `err.log`, byte for byte.
- Every number in findings row F428, against the replayed table.

Verdict by the issue's rule: supported if every decisive number reproduces exactly, refuted if one differs, undecided if the script cannot run.
