# T1139 · Replay plan for T722

Written before any replayed value. Full replay, no subset.

## Code and inputs

- Worktree of origin/main at b2c64585, scripts unchanged.
- Research checkout `~/Source/voynich-research` at 816e49d8.
- Data `~/Source/voynich-log/dl` and `dl/bible`.
- Python 3.14.7, NumPy 2.5.5 from `uv run --no-project --with numpy`. T722's
  README names a local venv instead.
- No solver binary and no worker pool in the executed paths.

## Commands

From the worktree root, one process at a time, BLAS threads 1, `nice -n 10`.

```sh
run() {
  nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t722_kinds.py \
    ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run --control  > results/t1139/replay/control.md
run            > results/t1139/replay/tables.md
run --describe > results/t1139/replay/complex.md
for m in gap edge draw glyph omit missed; do run --mutate=$m; done   # each must exit nonzero
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t1139_t722_graph.py
```

The script makes and removes its own temporary folder under `results/t722/`.
It writes no other file. `scripts/t1139_t722_graph.py` is a sed-patched copy of
`t722_graph.py` that reads and writes under `results/t1139/replay/`.

Seeds and draws are fixed in the old code (ten seeds, 2,000 page draws).

## Run time

One probe, printing times only: load 7.7 s, one ten-seed sample of B 11.3 s.
Control needs 4 samples and the tables 12, so the whole replay should take
under 5 minutes. Cap 1800 s per command.

## Comparison and rule

Byte comparison of `control.md`, `tables.md`, `complex.md` and `t722.svg` with
`results/t722/`, then every number in T722's README and plan and in F813.
Supported if every decisive number reproduces exactly, refuted if one differs,
undecided if a script cannot run. The SVG footnote records the host, so a
difference confined to it does not count.
