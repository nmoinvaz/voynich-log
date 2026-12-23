# T1217 · Replay T744

[Issue 820](https://github.com/nmoinvaz/voynich-log/issues/820). Written before any scored run.

## Commands

From the worktree root: `bash scripts/t1217_run.sh`. It runs, in order, one process at a time at
nice 10, with `R=~/Source/voynich-research` and `DL=~/Source/voynich-log/dl`:

```sh
t744_shared.py $R $DL/bible scripts $DL fixture
t744_shared.py $R $DL/bible scripts $DL gate                  # > replay/gate.md
t744_shared.py $R $DL/bible scripts $DL score                 # > replay/tables.md
t744_source.py $R $DL/bible scripts $DL                       # > replay/audit.md
t1217_graph.py                                                # > replay/graph.md, replay/t744.svg
t744_shared.py $R $DL/bible scripts $DL score --mutate=mass   # and page, tie, gate: must fail
t744_source.py $R $DL/bible scripts $DL --mutate=offset       # must fail
```

Seeds are the scripts' own: 744 and 1744. Python 3.14.10 with numpy 2.5.5 through `uv`, `-I -B`.

## Run time

The `fixture` step alone took 0.47 s. The full replay is expected to take under 5 minutes of one
process, so nothing is subsetted.

## Changes against the old commands

- `scripts/t1217_graph.py` is a sed copy of `t744_graph.py`. Only its folder changes from
  `results/t744` to `results/t1217/replay`.
- T744 used `~/Source/negative-mass/.venv/bin/python3`, which this machine does not have.
- `dl/t744_gc/voyn_101.txt` was missing here. Fetched 2026-12-22 from
  <https://www.voynich.nu/data/voyn_101.txt>. SHA-256 matches the pinned
  `f278a451d873c520f7ab509c4af12152698a1d3efd2353924e177a565c17ba7e`.
- `score` still reads the committed `results/t744/gate.md` to check the frozen gate. It writes nothing
  there.

## Checks

- `cmp` of `gate.md`, `tables.md`, `audit.md` and `t744.svg` against `results/t744/`. The SVG footnote
  names the host machine, so that line may differ.
- Every number in `results/t744/README.md` and finding F838.
- No solver is called. `t156_161.py` is imported down the chain, but T744 reports no drift value.
- No script under `scripts/` that T744 imports was changed after its results commit `5c175467`.
