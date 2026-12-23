# T1155 plan: replay T550

Issue #758. Written and committed before any replay run.

## Command

From the worktree root, with SCRATCH an empty folder:

    sh scripts/t1155_run.sh SCRATCH

It runs, from `~/Source/voynich-research`, with `PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B`:

    scripts/t1155_one_worker.py scripts/t550_budget.py REPO BIBLES SCRATCH/work DL results/t1155/replay DL STAGE
    scripts/t550_report.py results/t1155/replay

STAGE is `controls`, `grid`, `recover` in that order. REPO is `~/Source/voynich-research`, DL is
`~/Source/voynich-log/dl`, BIBLES is `DL/bible`. The last DL is SLOTDL (`DL/t463_v4j`).

- Argument order is the script's usage line. Seeds are fixed in the script (fit 480-482, hidden 521, T535 610).
- `t1155_one_worker.py` cuts the script's two-worker pool to one. No script is patched.
- `recover` is expected to stop with "control-failed" (exit 1), as logged. The `verdict` stage was never run
  by T550 and asserts a passed recovery, so it is not replayed.
- No third-party packages: `python3.14` directly, Python 3.14.7. The old run did not record its version.
- No script calls the Rust solver, so it is not built. Solver commit at this checkout: 73d38a1c.
- Revisions: voynich-log 842fd7e8, voynich-research 816e49d8.

## Time and scope

The `time` stage (one B text at s 2, f .08, one T535 already scored) took 13 s: generate 3, read 2, measure 5.
50 texts at 10 to 60 s each come to 10 to 50 minutes of one process on this loaded Mac. This is under 1 hour,
so all of T550 is replayed: controls, all 48 grid texts, the hidden text and the report.

## Comparisons

- `controls.json`, `controls.md`, `grid.json`, `hidden.json`, `recover.json`, `t550.md`, `t550.svg` against
  `results/t550/`: byte for byte, then value by value without the `seconds` timing fields.
- `run.log` without the timing column.
- The hidden text against `results/t550/hidden/`; the 48 grid texts and layouts against commit 6b9743d
  (branch `agent/t550-vocab-budget`). Hashes go to `replay/texts.sha256`.
- Every number in row F634, and the claim that the 12 s 3 and s 3.5 text pairs are byte-identical.

## Rule (issue #758)

Supported if every decisive number reproduces exactly or files are byte-identical. Refuted if a decisive number
differs. Undecided if a script cannot run. Run times are not decisive. `PYTHONHASHSEED=0` fixes the drift
values, but drift rho and p are listed as not decisive: F634 does not rest on them.
