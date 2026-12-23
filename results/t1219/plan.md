# T1219 · Replay of T753

Issue 822. Fixed before any T753 script was run for output.

## Scope

Full replay, no subset. Loading the inputs took 0.70 s and one of the 120
gate copies 0.06 s on this host, so the whole replay is well under 1 hour
of one process. The timing run used only synthetic marks and printed no estimate.

## Commands

`sh scripts/t1219_run.sh` runs, in order, one process at a time at `nice -n 10`
with one BLAS thread. `D` is
`~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl`.

| Step | Command | Output in `results/t1219/replay/` |
|---|---|---|
| gate | `t753_gaps.py D gate` | `gate.md` |
| score | `t753_gaps.py D score` | `tables.md` |
| graph | `t1219_graph.sh`, which runs `t753_graph.py` | `t753.svg` |
| T749 control | `t749_gaps.py D --control` | `t749_control.md` |
| T749 score | `t749_gaps.py D` | `t749_tables.md` |
| seven faults | `t753_gaps.py D score --mutate=...` | `mutations.txt` |

Python is `uv run -q --no-project --python 3.14 --with numpy python -I -B`
(3.14.10, NumPy 2.5.5). The graph needs no NumPy and uses `python3.14 -I -B`.
T753 used `~/Source/negative-mass/.venv`, which this host does not have.
Seeds are the scripts' own (1749 planting, 749 bootstrap).

The T749 steps are extra. They regenerate the T749 baseline numbers that the
T753 README quotes.

## Wrappers

- `scripts/t1219_run.sh` runs the steps and records exit codes in `exits.txt`.
- `scripts/t1219_graph.sh` copies `t753_graph.py` and `data_graphs.py`
  unchanged into a temporary tree, since the script writes into
  `results/t753/`. No old script is edited or patched.

## Comparison

`gate.md` and `tables.md` must be byte-identical to `results/t753/`. The T749
outputs are compared with `results/t749/`. The SVG may differ only in the
footnote's host string (CPU, memory, OS). Each fault must stop at its check.
The headline numbers of the README and F845 are matched against the replay.
Verdict as the issue's rule states.

`score` checks the committed `results/t753/gate.md` against its own gate. If
the gate differs, it stops there and the gate difference decides the verdict.

## Not decisive

T753 computes no drift rho or p, so the hash seed bears on no number here.
No script calls the solver. It was built at solver commit `73d38a1c` as a
standing step and is unused.

## Inputs

| File | sha256 |
|---|---|
| `ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `results/t663/tables.md` | `90a0cf6877b844ef7729ffad87b1f847250b7d2cb32cad006b60182fa01fae0c` |
| `results/t735/tables.md` | `6bdf5c88cc12f19c2b175bd3e5b521a5efab31c09297c4dd7c4719e31417e9c7` |
