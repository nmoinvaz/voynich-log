# T1174 · Replay plan for T731

Replay the whole of T731. No subset, no pool, no solver, no `js()` drift.
T731's scripts are unchanged and take seed 731 (and 727 inside the chain)
from their own code.

Research checkout revision: 816e49d8. Data: `~/Source/voynich-log/dl`.
Python 3.14.7, NumPy 2.5.5 through `uv run --with numpy`. The original
used a local venv interpreter.

## Commands

From the worktree root. `R` is `results/t1174/replay`.

```sh
run() {
    nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t731_match.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run fixture
run control > $R/control.md
run score > $R/tables.md
run control --mutate=comma   # and tie, edge, prior: each must stop at its own check
nice -n 10 uv run -q --no-project python -I -B scripts/t1174_t731_graph.py
```

`scripts/t1174_t731_graph.py` differs from `scripts/t731_graph.py` only
in its output folder, so it reads the replayed tables and writes
`$R/t731.svg`.

## Run time

Measured small steps: the fixture takes 0.5 s and loading one section's
sources 1.9 s. Expected total is under 10 minutes. Cap: 1 hour.

## Comparison

Byte comparison of `control.md`, `tables.md` and `t731.svg` with
`results/t731/`. Every number in F820 and in the T731 README is checked
against the replayed tables. Decisive: all table values and the decision
rows. The graph's host footnote is not decisive.
