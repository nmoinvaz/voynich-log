# T1812 (issue #1420): success rate per blind restart

Build task, no verdict on the manuscript. Both options are built and off by default. Neither is shown to beat base (**undecided** under the plan's rule): each read 15 of 24 restarts against base's 10, one-sided Fisher p = .12.

On the T580 tune cipher with blind splits, seeds 6 to 11, four restarts each:

| Variant | Restarts | Read at least .5 | Share | CPU hours | Successes per CPU hour | Best joint | Letters at best joint | Fisher p over base |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| base | 24 | 10 | .417 | 1.291 | 7.75 | -159,009.63 | .9070 | |
| start (frequency matched) | 24 | 15 | .625 | 1.302 | 11.52 | -159,039.52 | .9066 | .124 |
| exchange (4 replicas, 350 sweeps each) | 24 | 15 | .625 | 1.339 | 11.20 | -159,370.86 | .9056 | .124 |

![letters recovered against joint](t1812.svg)

Per restart (letters, split match, joint) is in `rows.jsonl`, CPU seconds in `cpu.jsonl`, and the states of the successful restarts in `states/`.

## Controls

| Control | Bar | Result |
|---|---|---|
| Plain and swap sampler against the enumerated posterior | total variation < .01 | at most .0033 |
| Exchange, every rung against its tempered posterior | < .01 | at most .0029 |
| Exchange that always accepts, cold rung | >= .01 | .264, .276 |
| Replay of round 2 blind seed 5, options off | byte identical | identical, sha256 `c05f7c9f...`, .9078 |
| Start state before any sweep, all 72 restarts | below .5 | at most .079 |
| Problem text under `PYTHONHASHSEED` 0 to 4 | one digest | one digest |

## What the numbers do and do not say

- Every success ends at a joint of -162,668 or higher, and every failure at -178,118 or lower. The highest joint picks a reading without the truth in all three variants.
- Base's rate on fresh seeds is 10 of 24 (95% Wilson interval .24 to .61), far above round 2's 1 of 12. At base's rate, 8 restarts all fail with probability about .013; at the interval's low end, about .11. This is one cipher, the development one.
- Exchanges are accepted 0.6% of the time, so the exchange variant behaves almost as four separate 350-sweep runs at temperatures 1 to 5 that keep the best. Its gain, if real, is not shown to come from the exchanges.

## Where the plan was wrong

- The power forecast used round 2's base rate of 1 in 12. At the observed 10 of 24, the test calls an option better only from about 17 of 24, so 24 restarts could not settle a gain of this size.
- The ladder's steps (ratio 1.71) are far too wide for a problem this size to exchange often. The ladder was fixed before the run and was not changed.
- CPU matching: calibration gave 350 sweeps per replica; exchange used 3.8% more CPU than base, inside the plan's 20%.

## Commands

| Command | Exit |
|---|---:|
| `cargo test --release` in `gibbs_t1812/` (`test.log`) | 0 |
| `scripts/t1812_run.sh replay` | 0 |
| `scripts/t1812_run.sh calibrate` | 0 |
| `scripts/t1812_run.sh score` | 0 |
| `scripts/t1812_run.sh summary` | 0 |
| `python3.14 -B -s scripts/t1812_graph.py` | 0 |
| `scripts/t1812_repeat.sh` (`repeat.txt`) | 0, 81 comparisons identical |

Build first with `CARGO_BUILD_JOBS=2 nice -n 10 cargo build --release` in `gibbs_t1812/`. `scripts/t1812_backup.sh` only commits partial results during a run. The solver ran on an Apple M5 shared with other jobs, two processes at nice 10.
