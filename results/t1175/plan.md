# T1175: replay of T735

Issue 778. The rule is the issue's. This file is committed before any run.

## Commands

`scripts/t1175_run.sh` runs, from the worktree root, one process at a time at `nice -n 10`:

```sh
py="uv run -q --no-project --python 3.14 --with numpy python -I -B"
args="$HOME/Source/voynich-research $HOME/Source/voynich-log/dl/bible scripts $HOME/Source/voynich-log/dl"
$py scripts/t735_lines.py $args control              > replay/control.txt
$py scripts/t735_lines.py $args score                > replay/tables.md
$py scripts/t735_lines.py $args control --mutate=M   > replay/mutate-M.txt  # M: exchange page odds edge
$py scripts/t1175_graph.py                            > replay/graph.txt
```

The seed is the script's own Random(735). Full replay, no subset.

## Differences from the old commands

- The old README used `~/Source/negative-mass/.venv/bin/python3`, which is not on this machine.
  uv supplies Python 3.14.10 and numpy 2.5.5.
- `scripts/t1175_graph.py` is `t735_graph.py` with its output folder changed by sed to
  `results/t1175/replay`. It then reads the replayed tables.
- `score` compares its control text with `results/t735/control.txt`, read only.

## Expected time

One synthetic page (20 lines, 16 marks, 10,000 exchanges) took 0.036 s. About 206 pages
in two readings gives under 1 minute for `score`. The whole run should take under 2 minutes.

## Decisive numbers

Every number in `results/t735/tables.md`, the old README and F830. `control.txt` and
`tables.md` should match byte for byte. The graph's footnote prints the host, so the SVG
may differ there only.

No script calls the solver. No drift value is involved.

## Inputs

- voynich-research 816e49d
- bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc  Source/voynich-research/voynich_20261028/data/ZL3b-n.txt
- b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f  Source/voynich-log/dl/ivtff/GC2a-n.txt
