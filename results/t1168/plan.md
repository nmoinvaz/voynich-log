# T1168 plan: replay T662 on its own scripts

Written before any replay run. Issue #771 holds the rule.

## Commands

From the worktree root, with `W=$PWD`, `R=~/Source/voynich-research`, `D=~/Source/voynich-log/dl`:

```sh
sh scripts/t662_run.sh $R $D $W/results/t1168/replay gate score report
python3.14 -I -B scripts/t662_graph.py $W/results/t1168/replay
python3.14 -I -B scripts/t1168_compare.py $R $D
```

`t662_run.sh` is run unchanged. It runs each script with `uv run --python ~/.local/bin/python3.14 --with numpy python -P -B` at nice -n 10, in two processes (ZL3b and IT2a, then GC2a). Seeds are the script's own: Random(662) and Random(6620 + extra).

One extra check runs the fixture mutation that T662's plan names. It must fail with "page pair fixture differs". It writes into a scratch folder.

```sh
python -P -B scripts/t662_turn.py . $D/bible $W/scripts $D <scratch> gate ZL3b --mutate=foldout
```

## Time

`scripts/t1168_time.py` on ZL3b took 0.24 s to load, 0.013 s for 1,000 draws and 0.08 s for 20 plants. The gate is expected to take under 1 minute. The full replay runs, with no subset.

## Scope

- Compared: every number in `results/t662/` (three gate JSON files, `t662.md`, the logs, `plan.md`, the graph) and in F743.
- F743's T658 constants are checked against `results/t658/tables.md`.
- Drift is not used.
- No script calls the solver, so it is not built. `git log -1 --format=%h -- solver` gives 73d38a1c.
- Inputs: voynich-research at 816e49d and `dl/ivtff` in the ledger checkout. Replayed at origin/main ba64a16a.
- `scripts/`, `results/t442`, `t586`, `t632` and `t662` are unchanged since T662's commit 94739aa6 for the files T662 imports.
