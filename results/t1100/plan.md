# T1100 plan: replay T719 on its own committed scripts

Written before any T719 step ran in full. Only the timing step below ran first. Its output went to a scratch folder and was not opened.

## Scope

Full replay, no subset. Verdict rule as fixed in issue #703.

- Scripts: `scripts/t719_halves.py`, `t719_expect.py`, `t719_graph.py` and their imports, unchanged. `git diff 27ca8fc2 HEAD` over the 92 imported modules and `results/t690` is empty (27ca8fc2 added T719's results). The hashes of `t719_halves.py` and `t719_expect.py` match `results/t719/order.txt`.
- Data: `REPO` = `~/Source/voynich-research`, `BIBLES` = `~/Source/voynich-log/dl/bible`, `DL` = `~/Source/voynich-log/dl`. T690 inputs come from `results/t690`.
- Outputs: `results/t1100/replay/t719/`. Nothing under `results/t719` or `results/t690` is written.
- Python 3.14.10, `-I -B`, at most 2 processes at `nice -n 10`.
- Solver: T719 calls none. `solver/` at 73d38a1c was built with `cargo build --release` anyway; `VOYNICH_APPROX` unset.

## Path fix

`scripts/t1100_run.sh` links `results/t1100/replay/t690` to `results/t690`, because `t719_expect.py` reads `RESULTS_DIR/../t690`. No script is patched.

## Commands

`sh scripts/t1100_run.sh WORKDIR` runs these in T719's order. `WORKDIR` is a scratch folder passed as T719's `SCRIPTS` argument.

    A = ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORKDIR ~/Source/voynich-log/dl results/t1100/replay/t719
    t719_halves.py A repro
    t719_halves.py A calib {ZL3b,IT2a} {A,B} {mi,same}
    t719_expect.py results/t1100/replay/t719
    t719_halves.py A gate {ZL3b,IT2a} {1,2,3,"5,A-1"}
    t719_halves.py A score {ZL3b,IT2a} 1,2,3,5,A-1
    t719_halves.py A boot {ZL3b,IT2a}
    t719_halves.py A report
    t719_graph.py results/t1100/replay/t719

## Time

Timing step: `repro` took 9.84 s (one process, load average 12.8 on 18 cores). It makes 6 pooled item 2 calls. The replay makes about 1,100 item 2 calls (8 calibrations, 10 gated cells of 60), most on smaller texts. Expected: 30 minutes of one process or less, about 15 minutes wall with 2.

## Comparison

`scripts/t1100_compare.py` compares every file in `results/t719` byte for byte where one is replayed, every JSON value, the logs, the hashes in `order.txt`, the two tables in T719's `plan.md`, and the numbers in F831. Expected difference: the host line in the footnote of `t719.svg`, which names the machine.
