# T1158 plan: does T596 reproduce on a replay of its own scripts?

Issue #761. Written and committed before the replay. The issue's rule is fixed.

## Commands

`scripts/t1158_run.sh SCRATCH` runs, from `~/Source/voynich-research`, with `W` the worktree, `L` =
`~/Source/voynich-log/dl`, `O` = `results/t1158/replay` and `S` a scratch folder:

```
PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B $W/scripts/t596_cut_coupling.py . $L/bible $S/work $L $O $L controls
PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B $W/scripts/t596_cut_coupling.py . $L/bible $S/work $L $O $L explain
nice -n 10 python3.14 -I -B $W/scripts/t596_plot.py $O
```

- `-P -s -B` with `PYTHONHASHSEED=0` is the script's own usage line. It asserts against `-I`.
- `measure` is not run: T596 stopped on its failed control, and the stage asserts that the control passed.
- No sed-patched copy and no path fix. `t1158_run.sh` only calls the old scripts. `t1158_time.py` timed one step.
- The script uses a pool of 2 workers.
- No numpy. No solver call (`solver` at `73d38a1c`, unused).

## Time

Measured: loading the texts 0.8 s, 20 bootstrap samples 0.08 s. The `controls` stage scores five texts at 1,000 samples
each, so about 1 minute in all. **Full replay, no subset.**

## Inputs

- Voynich B from `~/Source/voynich-research` (`816e49d`) and `dl`; model texts `results/t581`, `results/t590`.
- `git diff 99d4cb4d HEAD` is empty for the imported repo scripts, `t596_plot.py`, `data_graphs.py`, `results/t581` and
  `results/t590`.

## What is compared

- `controls.json`, `controls.md`, `explain.json`, `t596.svg`: byte for byte.
- `t596.json`: the script writes `verdict` and `controls`. The committed file also has an `exploratory` key, which no
  committed script writes. Compare `verdict` and `controls` with the replayed file and `exploratory` with the replayed
  `explain.json`.
- Every number in `t596.md` and F669 against the replayed JSON.
- `t596.svg` has a footnote naming the host, so a difference there alone is not decisive.
- **Decisive**: all numbers in the JSON files, `controls.md`, `t596.md` and F669, and the control's pass or fail. T596
  has no drift rho or p.
