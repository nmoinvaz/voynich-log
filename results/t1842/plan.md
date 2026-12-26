# T1842: the window's controls with the space-aware decipherer

Issue: see `tasks.csv` (T1842). Follows T1841 (F1923) and T1831 (F1922). Forecast: [t1842_forecast.md](../t1842_forecast.md).
Fixed before any window control is solved with gibbs_t1841.

## Runs

* The 40 control problems of `dl/t1820_window/problems` (10 letter models; parts A and B; clean and noisy), rebuilt by
  `scripts/t1841_space.py` as merged in F1923 (`t1842_fleet.py problems`, into `dl/t1842_problems` with their hashes).
* Each problem runs with key one (`gibbs_t1841 solve`) and key two (`gibbs_t1841 two` with T1820's stage 2): 80 runs.
  T1820's schedule (1000 annealing sweeps from temperature 5, 200 at temperature 1, up to 50 argmax sweeps, 10 swap
  proposals per unit), 24 restarts, restart seeds `restart_seed(problem, 3, r)` for r = 0 to 23, as in the window.
* On voynich-sprite1 to 4, through T1828's runner (`scripts/t1828_run.py`, `--only control`) in T1827's shards, with
  the repository at d9e18321 copied to `~/t1842/repo` and gibbs_t1841 built there (`t1842_fleet.py kit`).
* The reading of a run is its restart with the highest joint. Its accuracy is T1806's letter score
  (`scripts/t1806_score.py`) against the control's true units.

## Rule

1. A control passes at .80 of its letters.
2. A letter model and key has power when all four of its controls pass (parts A and B, clean and noisy), as T1831's
   plan read the forecast's rule 1. A pair with power carries 6 of the window's 120 cells.
3. **Supported** when at least 90 of the 120 cells have power; **refuted** otherwise.

90 is the number of cells with power that T1831's rule needs before it can call the window refuted. Only when this task
is supported does the full window (decoys and manuscript, T1831's rules unchanged) follow, as its own task.

## Abstain

A run that does not finish after the keeper's three restarts leaves its pair without power. If any control's accuracy,
recomputed here from its report and the rebuilt problem files, differs from the sprite's, the task stops and reports the
difference before any verdict.

## Scoring

`PYTHONHASHSEED=0 python3.14 -B -s scripts/t1842_score.py ~/Source/voynich-log/dl results/t1842` writes
`controls.csv`, `power.csv` and `verdict.json`. No decoy or manuscript problem is solved in this task.
