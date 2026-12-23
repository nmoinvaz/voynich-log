# T1199 plan: replay of T901

Committed before any replay run. Rule: issue #802. Base: origin/main 351c24b8.

## Commands

Run from the worktree root, in this order, one process each:

1. `scripts/t901_run.sh gate results/t1199/replay`
2. `scripts/t901_run.sh score results/t1199/replay`
3. `nice -n 10 uv run -q --no-project --python python3.14 python -I -B scripts/t1199_t901_graph.py`
4. `T901_PY_FLAGS= scripts/t901_run.sh score <scratch folder>`, to check the old claim that the
   score is the same without -I.

The first two are the old script unchanged, with its own seeds (`Random(f'901:{label}')`), 999
draws and 40 sets an arm. `t1199_t901_graph.py` is `t901_graph.py` with two paths moved by sed: it
reads the replayed JSON files and writes the figure under results/t1199/replay/.

No multiprocessing pool is used by these steps. No solver. No script here imports t156_161, so no
number depends on the hash seed.

## Run time

One step on shuffled word order (ZL, no manuscript statistic printed) took 7.4 ms per copy for the
new statistic and 5.7 ms for T881's, on a loaded machine. That gives about 47 minutes for the gate
and 3 minutes for the score, about 50 minutes in all. This is under 1 hour, so the replay is full:
no subset. Time cap 3 hours.

## Compared

- gate.json, score.json and t901.svg byte for byte with results/t901/.
- Every number in results/t901/README.md, plan.md and the F1015 row against the replayed files.
- Not replayable: the pilot counts in the README's Limits (8 to 11 and 4 to 7 of 100 sets). No
  pilot script is committed. The gate without -I is not rerun; only the score is.
