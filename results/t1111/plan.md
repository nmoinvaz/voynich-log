# T1111 · Replay T808

[Issue 714](https://github.com/nmoinvaz/voynich-log/issues/714). Written before any replay run.

## Scope

Full replay: all 240 orders, all modes, all five mutations. No subset.

## Scripts

`scripts/t1111_t808_order.py` and `scripts/t1111_t808_graph.py` are sed copies of the T808
scripts. One line differs in each: the output folder is `results/t1111/replay` instead of
`results/t808`. The old scripts are not changed. Neither uses a pool or the solver.

## Commands

Python 3.14.7 through uv, standard library only. The thread variables of the T808 README are set
to 1. `py` stands for `nice -n 10 uv run -q --no-project python -I -B`.

```sh
py scripts/t1111_t808_order.py gate
py scripts/t1111_t808_order.py all
py scripts/t1111_t808_order.py verify
py scripts/t1111_t808_graph.py
py scripts/t1111_t808_graph.py --verify
py scripts/t1111_t808_order.py gate --mutate=orientation   # expected to fail; same for
                                                           # contact, threshold, coverage, baseline
```

## Run time

One step (load the inputs, then build all frames for N002 and S062, writing nothing) took 0.6 s of
CPU and 13 s of wall time at load average 171: 7.4 s to load, 2.8 s per order. A 240-order sweep is
then about 11 minutes. `all` plus `verify` should take about 25 minutes. Cap: 1 hour.

## Comparison

Every file in `results/t808` except its plan and README is compared byte for byte with the replayed
file. Numbers in the T808 README and in F896 are compared one by one with the replayed CSV files.
`inventory.csv` reads the current ledgers, which have grown since T808 froze them; a difference
there is traced to the input that changed. Replayed files over 100 kB are recorded by hash in
`replay/texts.sha256`.

## Verdict

The issue's rule: supported if every decisive number reproduces exactly (or files are byte
identical); refuted if a decisive number differs; undecided if a script cannot run.
