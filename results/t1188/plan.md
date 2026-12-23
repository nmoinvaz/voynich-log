# T1188 plan: replay of T791

Written before any replay output.

## Commands

`scripts/t1188_run.sh` runs these in order, one process at nice 10, into `results/t1188/replay/`:

1. `scripts/t791_run.sh fixture|gate|score|report OUT` (unchanged; Random(791), gate Random(793))
2. `scripts/t1188_t791_graph.py`: copy of `t791_graph.py` with only the folder `results/t791` replaced
3. `scripts/t791_linec.py GC2A TABLES` (unchanged; numpy seed 4), against `linec.txt`
4. `scripts/t1188_t791_shapes_44d2.py GC2A TABLES OUT/first_gate gate`: `t791_shapes.py` exactly as
   at commit 44d2c835 (Random(792)), against that commit's `gate.json` and the first gate table in
   `plan.md`

Python 3.14 with numpy, as in the original. Input GC2a-n.txt, sha256
`b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f`, matches the logged one.

## Scope and time

Full replay, no subset. One test per stratification took about 0.07 s on this loaded machine; the three
stand-in runs need about 11,600 tests, so about 15 minutes. Time cap one hour.

No solver, no multiprocessing pool and no drift score are involved.

The pre-filing check "+8 on shape 3 alone found in 49% to 64% of runs" has no committed script and is
not replayed.

## Rule

Supported if every decisive number reproduces or the files are byte-identical; refuted if a decisive
number differs; undecided if a script cannot run.
