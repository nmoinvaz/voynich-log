# T1015 plan: replay T566

Issue #618. Written and committed before any replay run.

## Commands

From the worktree root:

    sh scripts/t1015_run.sh results/t1015/replay/t566 <scratch folder outside the repo>

With `PYTHONHASHSEED=0 nice -n 10` (Python 3.14.5, no third-party packages), for each stage
`controls`, `grid`, `recover`, `verdict`:

    python3 -P -s -B scripts/t1015_one_worker.py scripts/t566_redrawn_chart.py \
      ~/Source/voynich-research ~/Source/voynich-log/dl/bible <scratch>/work ~/Source/voynich-log/dl \
      results/t1015/replay/t566 ~/Source/voynich-log/dl <stage>

then, on a scratch copy of the JSON files beside links to `results/t535` and `results/t565`:

    python3 -P -s -B scripts/t566_report.py <scratch>/rep/t566 \
      ~/Source/voynich-research ~/Source/voynich-log/dl/bible ~/Source/voynich-log/dl

- Argument order is each script's usage line. Seeds are the scripts' own.
- `-I` is not used: the script asserts that `PYTHONHASHSEED=0` is read.
- The wrapper leaves T566's script unchanged and cuts its two-worker pool to one. No patched copy.
- Revisions: voynich-research 816e49d8, voynich-log 225930e2. No script under `scripts/` that existed at
  T566's results commit (e786424) has been modified since.

## Scope and time

One B text at k 3 (seed 580, not one of T566's) took 4.4 s to generate, read and measure. The logged per-text
times of T566 add to about 180 s. The whole of T566 is replayed (17 texts and the control), expected under
5 minutes. Each stage is capped at 1,800 s.

## Comparisons

- Every file of `results/t566/` that a script writes, byte for byte, then number by number. The `seconds`
  fields are timings and are expected to differ.
- The fit-grid and hidden-setting texts against those on `agent/t566-kept-chart` at e786424.
- Every number in findings row F639.

## Rule (issue #618)

Supported if every decisive number reproduces exactly or files are byte-identical. Refuted if a decisive number
differs. Undecided if a script cannot run.
