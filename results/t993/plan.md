# T993 plan: replay of T667 (F758)

Full replay, no subset. One F1 load and control step took 6 s, of which the
controls were 0.3 s. The full run is expected to take under 5 minutes.

Old scripts run unchanged from the worktree root. Seeds are their own
(663 and 1663). No multiprocessing pool is involved. Python comes from
`uv run --with numpy`; the old README used another environment's Python.

`PY` below is `nice -n 10 uv run -q --no-project --with numpy python -I -B`.
`ARGS` is `~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl`.
`OUT` is `results/t993/t667`.

1. `PY scripts/t667_length.py ARGS > OUT/tables.md`, then `diff` against
   `results/t667/tables.md`.
2. `PY scripts/t993_t667_graph.py > OUT/graph.md`. This is a sed copy of
   `t667_graph.py` with only its root folder moved to `OUT`, since the
   original writes over `results/t667/t667.svg`. Then `diff` the two SVGs.
3. `PY scripts/t667_length.py ARGS --controls`, which the old README says
   stops before measurement.
4. The same command with `--mutate=` set to `variance`, `limit`, `edge`,
   `split`, `page`, `plant` and `list`. Each should stop at a check.
5. `PY scripts/t993_compare.py` checks every number in the old README and in
   findings row F758 against the replayed output.

Decisive: every number in `results/t667/README.md` and F758, and the verdict
word. A difference only in the SVG's host or style lines is not decisive.
The whole run has a 30 minute cap.
