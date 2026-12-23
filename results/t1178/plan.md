# T1178 · Replay plan for T745

[Issue 781](https://github.com/nmoinvaz/voynich-log/issues/781). Rule as
fixed in the issue. Target: every number in `results/t745/` and in F835.

## Scope

The whole of T745, with no subset. One planted trial took 0.45 s of CPU
and loading 0.47 s (`scripts/t1178_time.py`, which shows no result). The
gate, the tables and the five faults should take under 2 minutes of one
process.

## Commands

From the worktree root, one process at a time:

```sh
run() {
    OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 \
        nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B \
        scripts/t745_gaps.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible \
        scripts ~/Source/voynich-log/dl "$@"
}
run --control > results/t1178/replay/control.md
run > results/t1178/replay/tables.md
for m in gap rank line tail edge; do run --control --mutate=$m; done
nice -n 10 python3.14 -I -B scripts/t1178_graph.py
```

## Differences from T745's commands

- T745 used `~/Source/negative-mass/.venv/bin/python3`, which this machine
  lacks. The replay uses Python 3.14.10 with NumPy 2.5.5 from `uv`.
- `scripts/t1178_graph.py` is `scripts/t745_graph.py` with one line changed,
  so that it reads and writes `results/t1178/replay/`.
- T745 piped each run into `diff`. The replay saves the output and then
  compares it with `cmp`.

## Comparison

- `control.md` and `tables.md`: byte for byte. Both are decisive.
- README and F835 numbers: each against the replayed `tables.md` or
  `control.md`.
- The five faults: each must stop at the check T745's README names.
- `t745.svg`: its footnote names the host, and this host differs. The
  footnote and any change of height it causes are not decisive. Every
  other line must match.

## Solver and drift

No T745 script calls the solver. `solver/` was built at 73d38a1c, whose
tree matches 0edb968c's. `VOYNICH_APPROX` is unset. The import chain
reaches `scripts/t156_161.py`, but T745 writes no drift value.
