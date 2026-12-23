# T1138 · Replay plan for T714

Fixed before any replay output. Base: voynich-log 6582f934. Research data: voynich-research
816e49d8. Full replay, no subset. No solver is called.

## Expected run time

A timing probe on synthetic data of similar size took 0.26 s for one term of one seed
(`t709_boot.weighted`, 8,000 pairs, 2,000 page draws). One estimate is about 5 s and the
chain needs about 50, so the main run should take under 10 minutes. It is capped at 1 hour.

## Commands

From the worktree root, one process at a time, with
`OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1`.
`py` is `nice -n 10 uv run -q --no-project --with numpy python -I -B`.
`ARGS` is `~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl`.

1. `py scripts/t714_glyphs.py ARGS > results/t1138/replay/tables.md`
2. `cmp results/t714/tables.md results/t1138/replay/tables.md`
3. `py scripts/t1138_t714_graph.py` (needs no numpy; reads and writes `results/t1138/replay/`)
4. `py scripts/t714_glyphs.py ARGS --mutate=M` for M in tie, end, tables, glyph, order, zero.
   Each must exit nonzero.

Seeds and draws are those inside the scripts (seed 709, 2,000 page draws, ten T369 seeds).

## Differences from the old run

- T714 ran under another project's Python environment. This replay uses `uv` with numpy.
- `scripts/t1138_t714_graph.py` is `t714_graph.py` with only the results folder changed.
- The T714 and T709 scripts create temporary folders under `results/t714` and `results/t709`
  of this worktree and remove them themselves. No committed file there is written.

## Comparison

Every number in `results/t714/README.md`, `tables.md` and F810. F810's "T709 and T713 rerun
identically" is covered by the byte checks inside command 1.
