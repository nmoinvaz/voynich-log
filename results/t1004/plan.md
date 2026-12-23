# T1004 plan: replay T583

Issue #607. Written and committed before any replay run.

## Commands

From the worktree root:

    sh scripts/t1004_run.sh results/t1004/replay

It runs, with `PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B` (Python 3.14.5, no third-party packages):

    scripts/t1004_one_worker.py scripts/t583_interior_y_origin.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl results/t1004/replay ~/Source/voynich-log/dl

- The argument order is the script's usage line: REPO BIBLES WORK DL OUTDIR SLOTDL.
- Seeds are the script's own: T535 B 610-614 regenerated, stored A and B 610-614 for the line-start shares.
- `-I` is not used: the script asserts that the environment is read (`PYTHONHASHSEED=0`).
- The wrapper leaves T583's script unchanged and cuts its three-worker pool to one. No patched copy.
- Revisions: voynich-research 816e49d8, voynich-log bff555bf. The scripts and inputs T583 reads are unmodified
  since its results commit db26e987.

## Scope and time

One B text (seed 580, not one of T583's) took 5.5 s to generate. Five texts and the scoring should take under
2 minutes. This is under 1 hour, so the whole of T583 is replayed. The run is capped at 1,800 s.

## Comparisons

- `controls.md`, `t583.json`, `t583.md`, `run.log` against `results/t583/`, byte for byte, then number by number.
  `t583.md` names its output folder, so that one path is expected to differ.
- Every number in findings rows F678 and F679.

## Rule (issue #607)

Supported if every decisive number reproduces exactly or files are byte-identical. Refuted if a decisive number
differs. Undecided if a script cannot run.
