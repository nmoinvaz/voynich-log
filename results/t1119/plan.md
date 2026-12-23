# T1119: replay plan for T709

Full replay, no subset. Run from the worktree root (origin/main 21334af5), one process, nice -n 10,
Python through `uv run -q --no-project --with numpy python -I -B`, one BLAS thread
(OPENBLAS_NUM_THREADS, VECLIB_MAXIMUM_THREADS, OMP_NUM_THREADS = 1).

Commands:

1. `scripts/t709_spaces.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl`
   into results/t1119/replay/tables.md, compared byte for byte with results/t709/tables.md.
2. The same command with each of `--mutate=weights|position|boundary|decision|prior`; each must exit nonzero.
3. scripts/t1119_t709_graph.py (copy of t709_graph.py with the input and output folder moved to
   results/t1119/replay), on the replayed tables; compare t709.svg.

Seeds are the script's own (T646's 368-377, NumPy default_rng(709), 2,000 draws). The script makes a
temporary folder under results/t709 and removes it itself; no file there is written over.

Expected time: the `--controls` step took 173 s wall (34 s CPU) on a loaded machine (load 105).
The full run should take under 30 minutes. Cap: 1 hour per command.

No solver is used.

Compared: every number in results/t709/README.md and tables.md, and findings row F797.
Verdict by the issue's rule.
