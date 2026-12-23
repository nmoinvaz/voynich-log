# T1228: replay of T773 (issue #831)

Hypothesis and rule are the issue's. Fixed before any replay run.

## Commands

`bash scripts/t1228_run.sh`: one process at a time at nice -n 10, Python 3.14, numpy unpinned (version recorded in the README), PYTHONHASHSEED=0 as in `t773_run.sh`. Outputs go to `results/t1228/replay/`.

The wrapper calls `scripts/t773_distance.py` unchanged with T773's arguments:

- `fixture`, and `fixture --mutate=` lowgate, nodmatch, linecls, d1flip, plantall, gateb, plantflat (each must exit 1)
- `count`, `count --inner`
- `gate R`, `gate R --inner`, `score R`, `score R --inner` for R = ZL3b, IT2a
- `report`

`t773_run.sh` is not used: it writes to `results/t773`.

## Copies

- `scripts/t1228_t773_graph.py`: `t773_graph.py` with the output folder changed to `results/t1228/replay` (one sed line).
- `scripts/t1228_distance_d3131920.py`, `scripts/t1228_distance_2e587a17.py`: the script as committed at those hashes, byte for byte, to replay the gate runs kept in `amend1/` and `amend2/`.

## Run time

Full scope, no subset. Measured on the coordinator Mac: fixture 3.1 s, count ZL3b 1.0 s. T773's own gate runs took about 3 min each (four in parallel). The 12 gate runs here are expected to take 40 minutes or less in sequence; time cap 90 minutes.

## Notes

- Ledger 91a070c4, research checkout 816e49d8.
- No solver, no multiprocessing pool, no t156_161 import.
- Expected non-identical bytes: paths and line numbers in the mutation tracebacks, and the host footnote of the graph.
