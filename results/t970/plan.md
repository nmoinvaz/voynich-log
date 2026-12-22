# T970 plan: replay T535

Issue #573. Written and committed before any replay run.

## Commands

From the worktree root, with OUT a scratch folder outside `results/`:

    sh scripts/t970_run.sh OUT

It runs, with `PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B` (Python 3.14.5, no third-party packages):

    scripts/t535_combined_edge.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl OUT/t535 ~/Source/voynich-log/dl
    scripts/t535_report.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl OUT/t535

- The argument order is the script's usage line: REPO BIBLES WORK DL OUTDIR SLOTDL.
- `-I` is not used: the script asserts that the environment is read (`PYTHONHASHSEED=0`).
- OUT holds links to `results/t509`, `t530` and `t531`, which the report reads beside OUTDIR.
- The main script is run through `scripts/t970_one_worker.py`. It leaves the file unchanged and cuts its
  two-worker pool to one worker, to keep to one compute process. This is the only departure.
- No path fix and no patched copy.
- Revisions: voynich-research 816e49d8, voynich-log ff4589cb.

## Scope and time

One B text took 7 s to write and 9 s to measure (on T531's seed 580, not a T535 text). The 20 texts, written
and then scored, should take about 10 minutes. This is under 1 hour, so the whole of T535 is replayed: 10
verdict texts, 9 ablation texts, the controls and the report. The run is capped at 3,600 s.

## Comparisons

- Verdict and ablation texts and layouts, byte for byte: `results/t535/` and, for the ablation texts, commit 5926a63.
- `t535.json`, `controls.md`, `t535.md`, `t535.svg`; `run.log` with its lines sorted.
- Every number in `results/t535/t535.md` and in findings row F606.

## Rule (issue #573)

Supported if every decisive number reproduces exactly or files are byte-identical. Refuted if a decisive number
differs. Undecided if a script cannot run.
