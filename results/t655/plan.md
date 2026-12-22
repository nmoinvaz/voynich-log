# T655 plan: fill the record gaps T483 and T648 left open

Issue #264. Reading only, plus reruns of standard-library scripts that finish in under a minute. No decoding and no new statistics.

## Question

Where is the record incomplete in the places a reader would check: empty control cells, STRUCTURE.md numbers with no logged count, rows T648 flagged, and early ideas that never got a task?

## Rule (from the issue, fixed before the work)

1. For each finding with an empty control cell, read its result file and script. Fill the cell with the control that was run and its result, or `none recorded`.
2. For each STRUCTURE.md number T648 found in no finding (item 10's 92-96%, 99% and 35% / 6.5%; the 1,391 / 2,220 word cores; the acrostic's 3 bits and 3.97), find the result file holding it and propose a finding row, or propose wording that drops it.
3. Check F396, F402, F346, F656 and the F086 / F196 conflict against their result files.
4. For each early idea with output in `early/2026-12-18-scratchpad/` or `scripts/*_result.md` and no task, propose a task row and a finding row from the stored output alone.

Every cell change cites path:line. No verdict changes, except where a result file contradicts the verdict; those are listed apart.

## How cells are judged

- A control is a text or run whose answer is known before the test: a planted positive, or a negative that must fail. A shuffle null or the Voynich's own baseline is not a control.
- Where a control was run, the cell says what it was, its result, and pass or fail where the file or rule says.
- Where none was run, the cell says `none recorded`, and names a comparison text only if the file shows one.
- Part 4 verdicts use log.py's words. With no rule fixed in advance, the verdict is exploratory.

## Reruns

Only scripts whose whole import tree is the standard library plus this repo's `scripts/`, checked before running and enforced at run time by `scripts/t655_rerun.py`, with a 60 s limit. Output goes to `results/t655/rerun/`.

## Control

`python3 -I -B scripts/t483_apply.py results/t655/corrections.csv .` must pass its dry run on the ledger at the branch head.

## Abstain

A cell whose source is ambiguous is listed as unsure rather than filled.
