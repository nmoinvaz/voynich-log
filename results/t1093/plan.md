# T1093 plan: replay of T646 (#696)

Written before the replay output was read.

## Commands

`gtimeout 4h sh scripts/t1093_run.sh`, one process at a time, nice -n 10, BLAS threads 1.
It runs T646's committed scripts unchanged with the arguments its README states
(archive, `dl/bible`, `scripts`, `dl`). Output goes to `results/t1093/replay/`.

- Python 3.14.7, numpy 2.5.5 through `uv run --no-project --with numpy`. No other package.
- Archive ~/Source/voynich-research at 816e49d8. Ledger at 99be9b73. No solver is used.
- No script in the job chain starts a pool on these calls, so no worker wrapper.

## Run time

T646 logged 73 min for ZL and 30 min for GC. One step measured today (GC): t219 25 s, t377 122 s
(T811 logged 109 s for t377). A full replay would be at least 103 min, so it is over 1 hour.
The timing step's outputs went to a scratch folder and were not read.

## Declared subset

- GC2a, the arm that carries F790: all 38 jobs and every scored row.
- ZL: only the jobs behind the ZL values F790 quotes (t327, t358, t369, t375, t383a, t434b),
  t219 and t225 (rows 1a, 1b), and t630, whose `zl/repro.json` the GC arm reads.
  The other 29 ZL jobs are not replayed.
- The exploratory script (the .099 and .048 in F790).
- The control check on the replayed ZL folder.
- The scorer twice: on the committed folders, and on committed ZL with replayed GC.

Expected: about 1 hour.

## Comparison

Each replayed file against `results/t646/`, byte for byte, then line by line where it differs.
Every number in `results/t646/README.md` and F790 within the subset. Run times, paths and
T419b's planted column (it follows Python's hash seed, as T646 records) are not decisive.
