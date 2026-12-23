# T1171 plan: replay T715

Fixed before any replay run. No subset: the full replay is expected well under 1 hour.

Timing step: the `fixture` mode (toy checks, no score) exited 0 in 0.27 s real.
The full `score` run is expected to take 1 to 20 minutes on the loaded machine.
It rebuilds the T667 and T704 tables and runs 2,000 page draws per sample.
Time cap: 60 minutes per command.

## Environment

- Ledger worktree at 2f4e9960, research checkout at 816e49d8, solver log 73d38a1c (no solver used).
- Python 3.14.7 with NumPy from `uv run --with numpy` (2.5.5). The original used a venv with NumPy 2.5.4.
- One process, nice -n 10. No script uses a pool or imports t156_161.

## Commands

```sh
run_parts() {
    nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t715_parts.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_parts fixture
run_parts score > results/t1171/replay/tables.md
run_parts control
run_parts fixture --mutate=suffix     # expected to fail
run_parts fixture --mutate=donor      # expected to fail
run_parts fixture --mutate=page       # expected to fail
run_parts control --mutate=sample     # expected to fail
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t1171_t715_graph.py
```

Seeds are the scripts' own (Random(715), Random(663) and the imports').

`scripts/t1171_t715_graph.py` is `t715_graph.py` with one line changed: the folder it
reads `tables.md` from and writes `t715.svg` to is `results/t1171/replay`.

## Comparison

- `tables.md` and `t715.svg` against `results/t715/`, byte for byte.
- Every number in `results/t715/README.md`, `plan.md` and findings row F807 against the replayed tables.
- Decisive: all table numbers and Carries flags, and the F807 numbers.
- Not decisive: the host line in the SVG footnote, which names the machine that drew it.
