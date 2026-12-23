# T1201 plan: replay T562

Issue #804. Written and committed before any replay run.

## Commands

From the worktree root, with WORK an empty scratch folder and SLOTDL as below:

    sh scripts/t1201_run.sh WORK SLOTDL

It runs, from `~/Source/voynich-research`, with `PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B`:

    scripts/t562_inner_lift_dose.py REPO BIBLES WORK DL results/t1201/replay SLOTDL
    scripts/t562_report.py          REPO BIBLES WORK DL results/t1201/replay

REPO is `~/Source/voynich-research`, DL is `~/Source/voynich-log/dl`, BIBLES is `DL/bible`.

- The argument order is each script's usage line. Seeds are fixed in the scripts: controls 680 and 750, doses 770-774.
- `-I` is not used: the script asserts that the environment is read (`PYTHONHASHSEED=0`).
- No script is patched. The script's own pool has two workers. The wrapper also copies `reading.md`, a hand-written
  input of the report, into the replay folder.
- SLOTDL is a scratch folder, because `dl/t463_v4j` is not on this Mac. `t463_v4j` is
  https://github.com/mzattera/v4j at 04ceb6ed79bd52e225b8deec87529123e0dbf37f (sparse checkout of
  `Transcriptions`, read as data only) and `ivtff` links to `DL/ivtff`. The three hashes match
  `results/t463/sources.md`: cecdb092...1c59, 345efcc4...419a, bf5b6d4a...afc.
- No third-party packages: Python 3.14.10. The old run did not record its version.
- No script calls the Rust solver, so it is not built. Last solver commit in this checkout: 73d38a1c.
- Revisions: voynich-log 1ac990c1, voynich-research 816e49d.
- `scripts/data_graphs.py` changed after T562 ran (403c154), so the graph may differ in layout.

## Scope and time

`scripts/t1201_time.py` on one control text (B, p_h 0, seed 680) took: setup 3.7 s, generate 1.9 s, read 2.1 s,
score 1.6 s. The replay has 4 control texts and 40 dose texts, so about 4 minutes of one process. This is under
1 hour, so all of T562 is replayed: controls, all 40 texts and the report. No subset.

## Comparisons

- `controls.md`, `t562.json`, `t562.md`, `t562.svg`, `run.log` against `results/t562/`: byte for byte, then value
  by value where they differ. `run.log` also with its lines sorted, since the pool returns texts in any order.
- All 40 texts and 40 layouts against commit 403c154 (branch `agent/t562-inner-lift-dose`), and the 8 seed-770
  pairs also against `results/t562/`. Hashes go to `replay/texts.sha256`; texts over 100 kB are not committed.
- Every number in `results/t562/` and in findings row F629. `plan.md`, `reading.md` and `TEXTS.md` are
  hand-written; the numbers in `reading.md` are checked against the replayed tables.

## Rule (issue #804)

Supported if every decisive number reproduces exactly or files are byte-identical. Refuted if a decisive number
differs. Undecided if a script cannot run. Run times and machine specs are not decisive.

Drift rho and p are not decisive: the scripts import `t156_161.js()`, which sums over a set, and F629 does not
rest on drift. `PYTHONHASHSEED=0` should fix them.

## Amendment 1, after the report step failed

The first pass ran `t562_inner_lift_dose.py` to the end (exit 0), then `t562_report.py` stopped with `IndexError`
(exit 1, `attempt1.log`). The report imports the run script, and through it `t518_slot_target.py`, which reads
`sys.argv[6]` (SLOTDL) at import (line 15). The report's usage line lists only five arguments.

The wrapper now passes SLOTDL as the report's sixth argument. The report does not use it. No script is changed, and
only the report step is rerun:

    sh scripts/t1201_run.sh WORK SLOTDL report

Seeds, comparisons and the rule are unchanged.
