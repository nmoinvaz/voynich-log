# T1194 plan: replay T835

Committed before any run into `results/t1194/`. The rule is the filed one (issue #797).

## Scope

The full replay. No subset: the estimate is under 1 hour of one process.

| Step | Time on one small step | Steps | One-process estimate |
|---|---:|---:|---:|
| gate, one shuffled copy | 1.15 s | 480 | 9.2 min |
| chance, one block of 2,000 shuffles | 2.3 s | 200 | 7.6 min |
| fixture, placebo, score, graph | seconds | 4 | under 1 min |

The timing drew shuffled copies only and printed no counts.

## Commands

Run from the worktree root:

    scripts/t1194_run.sh fixture gate
    scripts/t1194_run.sh placebo score chance graph

Each step runs under `nice -n 10` with `uv run --no-project --python python3.14 --with numpy python -I -B`.
`OMP_NUM_THREADS` and `VECLIB_MAXIMUM_THREADS` are 1, as in `t835_run.sh`.
Data is `~/Source/voynich-log/dl/ivtff`. Both file hashes match T835's plan.

`score` is expected to exit non-zero: T835's README says it refuses to run on a failed gate. It stops
before it reads the manuscript text.

## Changes around the old scripts

| File | What it does |
|---|---|
| scripts/t1194_run.py | imports T835's modules unchanged and sets `WORKERS = 1` (was 3), so two processes run |
| scripts/t1194_run.sh | takes the place of `t835_run.sh`: writes to `results/t1194/replay/`, logs exit codes |
| scripts/t1194_graph.py | `t835_graph.py` with its one output path changed by sed |

Each gate run and chance block has its own seed, so the worker count does not change results.

## What decides

Decisive: every number in `fixture.json`, `gate.json`, `placebo.json` and `chance.json`, the counts and
tables in T835's README, and the numbers in F928. The JSON files should be byte-identical.

The graph holds a footnote with the machine's chip, memory and macOS version. A difference there alone
is not decisive.

No drift value is computed: T835 does not import `t156_161.py`. No solver is called.
