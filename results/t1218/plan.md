# T1218 · Plan: replay T751

Issue #821. Branch runs/i821-t1218. Written and committed before the replay. The rule is the one fixed in the issue.

## Scope

The full replay, no subset. One gate chunk (`gate 0`) took 1.15 s on voynich-macmini-i226-me at load 11, written to a scratch folder with its output unread. The 20 phases and the graph should take well under 1 minute of one process.

## Commands

`scripts/t1218_replay.sh`, which calls `scripts/t1218_run.sh PHASE [ARG]` in this order:

* `fixture`, then `fixture --mutate=NAME` for join, edge, rank, line and tail
* `gate 0` to `gate 3`, then `gate_report`
* `score All`, `score A`, `score B`
* `post All`, `post A`, `post B`
* `report`, then `scripts/t1218_graph.py`

Each phase runs as T751 ran it: `PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B scripts/t751_join.py . ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl OUT PHASE [ARG]`, from `~/Source/voynich-research`. Python 3.14.10, numpy 2.5.5. Seeds are the script's own: `Random(751)` and `Random(1751000 + copy)`.

The coordinator asked for `-I -B`. T751's own flags are kept instead: `-I` ignores `PYTHONHASHSEED`. The replay's comparison script runs with `-I -B`.

## Patched copies

| Copy | Change from the original |
|---|---|
| `scripts/t1218_run.sh` (from `t751_run.sh`) | `S` is this worktree's `scripts/`, `OUT` is `results/t1218/replay` (or `T1218_OUT`) |
| `scripts/t1218_graph.py` (from `t751_graph.py`) | reads and writes `results/t1218/replay` |

No T751 script or imported module differs from commit 6ad3d405 (T751's results). No solver is called. `t156_161.py` is imported through the chain, but T751 computes no drift.

## Inputs

| File | sha256 |
|---|---|
| `voynich-research/voynich_20261028/data/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `voynich-research/voynich_20261028/data/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `voynich-log/dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t735/tables.md` | `6bdf5c88cc12f19c2b175bd3e5b521a5efab31c09297c4dd7c4719e31417e9c7` |

## What is compared

* `cmp` of every JSON, `gate.md`, `tables.md`, `t751.svg` and log in `results/t751/`.
* Logs of the five mutations: after replacing the script folder path, which the tracebacks print.
* `done.*.txt`: exit code only, since they carry the time of day.
* Every number in F841 and in T751's README against the replayed JSON.
* All of T751's statistics are decisive. No drift rho or p is involved. The graph's footnote prints machine specs, so a difference there is not decisive.
