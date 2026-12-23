# T1184 plan (issue #787): replay T785

Written before the replay. Verdict rule: the one on #787.

## Scope

Full replay, no subset. All 16 jobs of `scripts/t785_run.sh` under `unpatched` and `rare`, T123 and T127 under the two `-discard` readings, the reader check (`t785_heads.py`) and the post hoc test 4 (`t785_planet_posthoc.py`), all with T785's arguments and seeds. Scripts are unchanged; none of them or their imports differs from T785's commit db35ce71.

## Command

```sh
scripts/t1184_run.sh results/t1184/replay /private/tmp/claude-501/t1184
```

One job at a time at `nice -n 10` (`t785_run.sh` is given job names, so it does not start its 4-way `xargs`). `t363_cribs` already runs its process pool with 1 worker. Python 3.14 with numpy. No solver is called. Research checkout at 816e49d8.

## Expected time

T785's logs sum to 22 minutes, without T127. Timed now: T373 24.8 s (T785: 11.9 s), T386 galen_slot 8.7 and 10.1 s (T785: 5.1 s). At twice the old times, about 45 minutes plus T127. Time cap: 2 hours.

## Changed inputs

`dl/bible/Vietnamese.xml` was missing when T785 ran and is present now. T127 should therefore get further than it did. It is run as is, and then again with that file left out of the overlay to compare with T785's output.

`dl/cantus/csv/chant.csv` is present, but `t785_run.sh` still writes a header-only one in its overlay, as in T785.

## Not decisive

T156 drift rho and p (hash-seed order in `js()`), and T203's two label p values (hash order, as T785 noted).
