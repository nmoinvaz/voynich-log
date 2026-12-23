## T1078 plan: replay T530 on its own committed scripts

Fixed before the replay run. Rule: issue #681.

### Commands

`scripts/t1078_run.sh WORK` runs these from `~/Source/voynich-research`, at nice -n 10, with `PYTHONHASHSEED=0` and BLAS threads 1.

- `python3.14 -P -s -B scripts/t530_edge_revisions.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORK ~/Source/voynich-log/dl results/t1078/replay`, log to `replay/t530.log`.
- `python3.14 -I -B scripts/t530_report.py results/t1078/replay`
- `python3.14 -I -B scripts/t530_graph.py results/t1078/replay`

`-P -s` replaces the issue's `-I`, as in the script's own usage line: the script asserts that `PYTHONHASHSEED` is not ignored.

No old script is patched. The wrapper links `results/t1078/t522` to `results/t522`, because the script reads `OUTDIR/../t522/B_seed540`. The link is not committed.

Seeds 590-594 and arms t530, r0 and t522 are the script's own. The script starts its own pool of 2 workers.

### Time and scope

`scripts/t1078_time.py` on section A seed 590, printing times only: setup 0.6 s, write 0.7 s, score 1.4 s. Load average was about 12.
The 30 writes and 30 scores are about 1 minute of one process. The full replay runs, with no subset.

### Comparison

- `cmp` of `replay/` against `results/t530/` on this branch.
- `cmp` of the r 0 and T522-arm texts, which main does not keep, against commit 90fda9a (`results/t530/TEXTS.md`).
- Every number in `controls.md`, `t530.json`, `t530.md`, `t530.log` and `t530.svg`. The log's line order depends on which worker ends first, so it is compared sorted.
- Every quantity in the F600 row, recomputed from the replayed `t530.json`.
- Expected differences: the host line in `t530.svg`, and any drawing change from `scripts/data_graphs.py`, which has changed since T530. No other script T530 imports has changed.
