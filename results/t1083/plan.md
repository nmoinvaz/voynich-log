# T1083 plan: replay T553

Issue #686. Written and committed before any replay run.

## Commands

From the worktree root, with WORK an empty scratch folder:

    sh scripts/t1083_run.sh WORK

It runs, from `~/Source/voynich-research`, with `PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B`:

    scripts/t553_h2_revisions.py REPO BIBLES WORK DL results/t1083/replay DL
    scripts/t553_report.py       REPO BIBLES WORK DL results/t1083/replay
    scripts/t553_explore.py      REPO BIBLES WORK DL results/t1083/replay DL

REPO is `~/Source/voynich-research`, BIBLES is `~/Source/voynich-log/dl/bible`, DL is `~/Source/voynich-log/dl`.
The last DL is SLOTDL.

- The argument order is each script's usage line. The seeds are fixed in the scripts (730-734; T535 seed 610).
- `-I` is not used: two scripts assert that the environment is read (`PYTHONHASHSEED=0`).
- `results/t1083/t535` links to `results/t535`, which the report reads beside OUTDIR. The link is not committed.
- No script is patched. No worker limit is needed: the scripts' own pools have two workers.
- No third-party packages. Python 3.14.10.
- No script calls the Rust solver. It was built anyway at this checkout (solver commit 73d38a1c).
- Revisions: voynich-log 71f26db6, voynich-research 816e49d.

## Scope and time

A probe on the positive control's known text (T535 B seed 610) took 0.7 s to import and set up, 1.5 s to
generate and 2.1 s to score. It matched `results/t535/B_seed610.lines.jsonl`. The replay generates about 62 texts
and scores 20, so about 3 minutes of one process. This is under 1 hour, so all of T553 is replayed: controls,
r 0, the `full` and `replace` arms, the report and the exploratory step.

## Comparisons

- The ten verdict texts and layouts, byte for byte, against `results/t553/`.
- The r 0 and `replace` texts and layouts, byte for byte, against commit 17f2065 (branch `agent/t553-h2-revisions`).
- `controls.md`, `t553.md`, `t553.svg`, `explore.md`, `explore.json`; `t553.json` value by value; `run.log` with
  its lines sorted.
- Every number in `results/t553/` and in findings row F630.

## Rule (issue #686)

Supported if every decisive number reproduces exactly or files are byte-identical. Refuted if a decisive number
differs. Undecided if a script cannot run.

## Amendment 1, after a first attempt stopped at control 2

The first attempt (`sh scripts/t1083_run.sh WORK`, exit 1 after 4 s) stopped in T518's classifier control:
`DL/t463_v4j/.../Interlinear_slot_ivtff_1.5.txt` is not on this Mac (`attempt1.log`). It had run control 1 only
(T535 B seed 610 reproduced byte for byte). No T553 text was generated or scored.

The missing input is a public repository that `results/t463/sources.md` pins. It is now SLOTDL, a scratch folder
passed as a second argument:

    sh scripts/t1083_run.sh WORK SLOTDL

- `SLOTDL/t463_v4j`: https://github.com/mzattera/v4j at 04ceb6ed79bd52e225b8deec87529123e0dbf37f, sparse
  checkout of the `Transcriptions` folder, read as data only.
- `SLOTDL/ivtff`: a link to `~/Source/voynich-log/dl/ivtff`.
- Hashes match `sources.md`: slot concordance cecdb092...1c59, EVA twin 345efcc4...419a, ZL3b-n.txt bf5b6d4a...afc.

Commands, seeds, comparisons and the rule are unchanged. No script is patched.
