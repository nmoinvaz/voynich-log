# T1220: replay of T755

[Issue 823](https://github.com/nmoinvaz/voynich-log/issues/823). Committed before any replay run.

## Commands

From the worktree root: `sh scripts/t1220_run.sh`. It runs one process at a time at `nice -n 10`:

| Step | Command | Expected |
|---|---|---|
| control | `t755_old.py REPO BIBLES scripts DL --control` to `replay/gate.md` | exit 0 |
| report | `t755_old.py REPO BIBLES scripts DL` to `replay/tables.md` | exit 0 |
| graph | `t1220_graph.py` to `replay/t755.svg` | exit 0 |
| mutate-* | the seven `--mutate=` options T755's report lists | nonzero, at the named check |

`REPO` is `~/Source/voynich-research`, `BIBLES` is `~/Source/voynich-log/dl/bible` and `DL` is
`~/Source/voynich-log/dl`. Seeds are the scripts' own (755 and 1755).

## Differences from T755's commands

- Python is `uv run --with numpy` on 3.14. T755's virtualenv is not on this machine.
- `scripts/t1220_graph.py` is a sed copy of `t755_graph.py` with one change: its folder is
  `results/t1220/replay`.
- The report run still reads the committed `results/t755/gate.md` for its own freeze check.

## Run time

The import and toy checks (`--mutate=unit`) took 0.33 s. The full list should take well under
10 minutes, so there is no subset.

## Scope

- Decisive: every number in `results/t755/gate.md` and `tables.md`, and in F846.
- Beside: T755's README tables, the graph (host line masked) and the seven deliberate errors.
- Drift is not computed by T755, so the hash seed note does not apply.
- No T755 script calls the solver. It was built anyway at solver commit 73d38a1c.
