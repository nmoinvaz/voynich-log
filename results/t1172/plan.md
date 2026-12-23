# T1172 plan: replay T727

Full replay, no subset. One process at `nice -n 10`, no worker pool and no
solver. Scripts are unchanged since 41b87b86. Research checkout 816e49d8.
Python 3.14.7 with NumPy 2.5.5 through `uv`; T727 used NumPy 2.5.4.

## Timing

Small steps: the toy fixture took 0.3 s and the corpus load 0.7 s, at load
average 18 to 32. Expected total is a few minutes, well under 1 hour. Cap:
600 s per run.

## Commands

From the worktree root:

```sh
py() { nice -n 10 uv run -q --no-project --with numpy python -I -B "$@"; }
joins() {
    py scripts/t727_joins.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible \
        scripts ~/Source/voynich-log/dl "$@"
}
joins control
joins score > results/t1172/replay/tables.md       # run twice, compare
joins control --mutate=comma                       # each must fail
joins control --mutate=overlap
joins control --mutate=threshold
joins control --mutate=prior
py scripts/t1172_t727_graph.py > results/t1172/replay/graph.txt
```

`scripts/t1172_t727_graph.py` is a sed copy of `t727_graph.py`. Its one change
reads and writes `results/t1172/replay` in place of `results/t727`.

Seeds are the scripts' own: Random(727) here, Random(723) and Random(663) in
the T723 reproduction.

## Comparison

- `tables.md`: byte comparison with `results/t727/tables.md`.
- `t727.svg`: byte comparison. The footnote names the host, so a difference
  confined to that line is not decisive.
- Every number in `results/t727/README.md` and in F816 against the replayed
  tables. All are decisive. No drift rho or p enters T727.
- Control exits 0 and each of the four deliberate faults exits nonzero.
