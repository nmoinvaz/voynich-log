# supported · T846 replay

Every decisive number of T846 and F932 reproduces. All seven CSVs in results/t846 are
byte-identical to the replay. The gate stops as untestable, as logged.

The full gate ran, with no subset. No script was edited and no path was patched.
The solver is not used. [Plan](plan.md) was committed at 70469113 before the run.

## Compared numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Plant calls of 100: ZL clear, ZL drawing, IT clear, IT drawing | 58, 56, 63, 43 | 58, 56, 63, 43 | yes |
| Required plant calls / allowed negative calls | 80 / 10 | 80 / 10 | yes |
| Negative calls, four cells | 0, 0, 0, 0 | 0, 0, 0, 0 | yes |
| Significance alone | 94, 99, 96, 92 | 94, 99, 96, 92 | yes |
| Mean planted R | .1050, .1062, .1063, .0966 | .105006, .106220, .106254, .096647 | yes |
| Mean planted R range (F932) | .097 to .106 | .097 to .106 | yes |
| Planted trials reaching R >= .10 that failed p <= .05 | 0 | 0 | yes |
| Clear: pages, ZL / IT | 23 / 23 | 23 / 23 | yes |
| Clear: paragraphs, ZL / IT | 47 / 48 | 47 / 48 | yes |
| Clear: interior pairs, ZL / IT | 341 / 339 | 341 / 339 | yes |
| T: pages, paragraphs, pairs, ZL | 6, 19, 125 | 6, 19, 125 | yes |
| T: pages, paragraphs, pairs, IT | 6, 19, 124 | 6, 19, 124 | yes |
| S: pages, paragraphs, pairs, ZL | 17, 28, 216 | 17, 28, 216 | yes |
| S: pages, paragraphs, pairs, IT | 17, 29, 215 | 17, 29, 215 | yes |
| Drawing: pages, paragraphs, pairs, ZL | 79, 90, 520 | 79, 90, 520 | yes |
| Drawing: pages, paragraphs, pairs, IT | 75, 85, 458 | 75, 85, 458 | yes |
| Excluded: pages, paragraphs, pairs, ZL | 74, 121, 767 | 74, 121, 767 | yes |
| Excluded: pages, paragraphs, pairs, IT | 73, 125, 791 | 73, 125, 791 | yes |
| Inventory equals T841's | yes | yes (asserted by the script) | yes |
| Page fixture mutation is caught | yes | yes | yes |
| Observed group score computed | none | none | yes |

## Files

| File | Against results/t846 |
|---|---|
| diagnosis, gate, inventory, panels, samples, toy, trials (.csv) | byte-identical |

The logs and exit.txt in replay/ are new. The original kept none.

## Commands

From the worktree root, each TREE an empty temporary folder.
The wrapper [t1245_run.sh](../../scripts/t1245_run.sh) copies scripts/ unchanged into TREE,
links the other results folders and runs t846_gate.py at nice 10 with one BLAS thread.

| Command | Exit | Result |
|---|---:|---|
| `scripts/t1245_run.sh $TREE` | 1 | writes the CSVs, then `ValueError: untestable` |
| `scripts/t1245_run.sh $TREE --verify`, TREE holding the original CSVs | 1 | every CSV verifies, then `untestable` |
| `scripts/t1245_run.sh $TREE --mutate=page` | 1 | `ValueError: page bootstrap contrast` |

All three exits are the expected ones. Python 3.14, numpy 2.5.5.
In the logs the temporary folder is written as $TREE.

## Notes on the text

No rounding slip was found.

F932 says "groups and thresholds frozen at 58ac6c29 before the gate". That commit holds only
results/t846/plan.md, so it freezes the grouping rule and thresholds. The panel and paragraph
lists, and scripts/t846_gate.py, first appear in 38ca32d1 with the results. The plan asks for
the lists to be committed before scoring. No score was computed, so no number is affected.

Not replayable: the README's statement that adding the diagnostic tables and the rational
threshold left earlier control files byte-identical. No earlier version is committed.
