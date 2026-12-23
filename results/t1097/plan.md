# T1097 plan: replay of T686 on its own committed script

Issue #700. Written and committed before any run of the replay.

## Rule (from the issue, fixed)

- Supported if every decisive number in the replayed scope reproduces exactly, or the files are byte-identical.
- Refuted if a decisive number differs, with the file:line of both values and the cause if found.
- Undecided if a script cannot run, with what is missing.

## Scope

Full replay, both stages of `scripts/t686_run.py`. No subset: it is far under one hour of one process.
Its seeds (19, 1, 2, 3; 1,200 lines each) are set in the script and unchanged.

## Script

`scripts/t1097_run_t686.py` is `scripts/t686_run.py` with four sed edits. No other old script is touched.

| Edit | Why |
|---|---|
| `LOG / "results/t686"` to `LOG / "results/t1097/replay"` | never write over T686 |
| `HEAD:results/t686/gate.json` to `HEAD:results/t1097/replay/gate.json` | the gate-committed check reads the replayed gate |
| `ProcessPoolExecutor(len(jobs))` to `ProcessPoolExecutor(2)` | 2 processes (4 before) |
| `ProcessPoolExecutor(gating.PROCESSES)` to `ProcessPoolExecutor(2)` | 2 processes (6 before) |

## Inputs

- Code: origin/main at the worktree's base, fc64f1b4.
- REPO: `~/Source/voynich-research` at 816e49d, read only.
- BIBLES: `~/Source/voynich-log/dl/bible`. WORK: a scratch folder.
- DL: a scratch folder of links to `~/Source/voynich-log/dl/*`, plus `timm_gen/.../Glyph.java` copied from
  `voynich-research/voynich_phase24/vendor/timm` (sha256 130222af0e736a79dbfa507b24d0a2d182169ece6899ea64ac9147fc11c5169e,
  the hash in T686's plan).
- Solver: no script here calls it. Built anyway, solver commit 73d38a1c; `VOYNICH_APPROX` unset.

## Commands

```
bash scripts/t1097_run.sh SCRATCH gate
git add results/t1097/replay && git commit     # the script refuses to score an uncommitted gate
bash scripts/t1097_run.sh SCRATCH score
python3.14 -I -B scripts/t1097_compare.py      # written after the run
```

`t1097_run.sh` runs `uv run -q --no-project --python python3.14 --with numpy python -I -B` under `nice -n 10`
from `~/Source/voynich-research`, with arguments `. BIBLES WORK DL gate|score`.

## Time

One small step, measured: generating the texts 2.6 s, gate of the first 1,200 lines 2.5 s.
The four gate jobs hold about 14,800 lines, so the gate should take under 1 min and the score a few minutes at most.

## Comparison

- cmp of `check.json`, `gate.json`, `gate.md`, `gate.log`, `scores.json`, `scores.md`, `tables.md`, `score.log`.
- Every number in the hand-written `report.md` and `plan.md`, and in findings row F773, against the replayed files.
- Generated text is not stored by the script; `check.json` carries its sha256.
