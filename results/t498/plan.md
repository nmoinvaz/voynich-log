# T498 plan: a sheet revised from its own previous version

Fixed before any scoring. Nothing has been run for this task.

## Hypothesis (the scribe's process)

The scribe composes as in T467: a sheet of prefix, core and suffix columns (200 rows each), a small chart and three
fingers. For a new quire he does not restock the sheet. He copies the old sheet and alters some rows: the part on a row,
or on the row beside it, written with one glyph changed. Each sheet descends from the one before, so the vocabulary
drifts progressively.

## Shared design

- Sheets change at each new quire (`$Q`), as in T487 (A: 11 sheets; B: 9). The first is T455's sheet of the section.
- T467's chosen setting: j = 0.5, s = 0.4, move = jump. The chart is T467's (same suiting prefix heads after each glyph);
  the suiting rows are recomputed from the sheet in use.
- The fingers stay where they are when the sheet changes. Revisions use their own generator, `t498-<seed>`, so the
  fingers draw as in T467.
- r grid, for both the control and the mutation text: {0.05, 0.1, 0.2, 0.4, 0.7, 1.0}. Seeds 455-459.
- All runs: `PYTHONHASHSEED=0` (drift sums over a set, so rho otherwise varies by about .001 between processes). Python
  is run with `-P -s -B`, not `-I`, because `-I` ignores `PYTHONHASHSEED`.

## Positive control: progressive by construction

At quire k each column keeps exactly round(200 (1-r)^k) of quire 0's rows. At each boundary the needed number of
surviving quire-0 rows, picked at random, are replaced, and so is the same share r of the rows already replaced. A new
row is the part it replaces with one unique mark appended (a symbol used once and never again), so it is never reused.
The mark keeps the part's first glyph, which the chart reads.

Pass: drift rho > 0.15 at some r in the grid in at least 4 of 5 seeds, A layout. Otherwise: control-failed, and nothing
further is run or scored.

## Mutation text

At each boundary, in each column, round(200 r) rows picked without replacement are overwritten. All sources are read
from the previous sheet.

Mutation rule: the source is the picked row or one of its two neighbours (uniform over the three; the column wraps
round). The new part is drawn uniformly from the source part's legal one-glyph edits (substitute, insert or delete one
glyph). Legal means every adjacent pair of the new part, start and end included, occurs in some part of the same column
of quire 0's sheet. So a prefix never takes a core glyph, a core holds core glyphs only, and the scribe writes no glyph
sequence his sheet did not show him. If the source has no legal edit, the row is left as it is.

## Controls (run and reported first)

1. Harness: Timm misses 7 traits in layout A and 4 in B.
2. r = 0 reproduces T467's chosen texts byte for byte (the 6 saved: A seed 455, B seeds 455-459) and its misses.
3. Legality: every word splits into a prefix, core and suffix of the sheet in use when it was written (all runs).
4. The positive control above.

Any failure: control-failed.

## Choice and scoring

Drift "matches" in a layout when the trait matches (`scorecard.match`: rho >= 0.1 and p < 0.01, as for the Voynich) in at
least 3 of the 5 seeds. Misses are T448's 12 traits (seed 448), median over 5 seeds.

r is chosen on A: among the r whose drift matches, lowest median misses, then lowest mean, then lowest mean distance in
bands. B's sheets and chart are built from B's words and scored with the chosen r, no retuning.

If no r matches drift on A, B is not scored and stays held out. For description only, the r with the highest median rho
on A is shown (its A texts saved, gates on A). That is the abstention.

## Decision rule (from the issue)

- favored if drift matches in both A and B, and median misses are at most 3 on A and at most 4 on B (T467's);
- refuted if no r matches A's drift while the control passes;
- otherwise undecided.

## Descriptive only

`gates.py` edge excess, singleton share and h2 at equal token counts (seed 455), beside the Voynich and r = 0.
