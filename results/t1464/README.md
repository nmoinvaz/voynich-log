# T1464: independent recount of T418c and T418c2

**Verdict: supported.** Every deciding value in T418c's tables reproduces under the stated rules plus the reviewed code's
conventions for the steps the reports leave open. The control call (FAIL, Latin plants found 0 of 10) follows. The exploratory
T418c2 rows (B: N +.37/+.53, FF -.19/-.15, SF -.48/-.43; shuffled-word plants) also reproduce, and none of them decides.

Scribe-process question: does a line that will not be filled end on a shorter word? In the logged tables, only lines whose text goes on do,
and the Latin control cannot score it.

## What ran
* `scripts/t1464_load.py`, `t1464_blind.py`: first pass, my own conventions, no reviewed code read (`blind_counts.csv`).
* Then the reviewed scripts were read. `t1464_recount.py` re-implements their stated rules in the standard library
  (no import of them). `t1464_run.sh` runs four jobs at nice 10. `t1464_compare.py` builds `checks.csv`.
  `t1464_run_delete.sh` and `t1464_sens.py` give the loader and sensitivity variants.
* Data `dl/ivtff/ZL3b-n.txt` (sha256 bf5b6d4a...) and `IT2a-n.txt` (7f27a8b0...), identical to the reviewed code's
  `voynich_20261028/data` copies; Latin Bible from `dl/bible/Latin.xml`. Solver not used.
* Two full runs (`run1`, `run2`) give byte-identical CSVs and `checks.csv` (cmp). Each run is a few minutes.

## Result

| Rows | Checks | Pass | FAIL |
|---|---|---|---|
| T418c Voynich and Latin tables, tallies, control call (deciding) | 182 | 182 | 0 |
| T418c2 controls, Voynich cells, plant counts (exploratory) | 394 | 394 | 0 |

Of the 182 deciding checks, 122 are exact (line counts, F, Sh, R, S2, F2, readings; all no-plant Latin pours 1 to 3 to the last
digit, including R 192.31). 60 are draw-based, within the plan's tolerance; the largest is IT2a B R lower end, -2.99 against
-2.52 (91% of its 0.51 tolerance, `t418c.md:33`).

| Deciding value | Logged | Own |
|---|---|---|
| ZL B lines full / short matched / full final | 1348 / 189 / 43 | 1348 / 189 / 43 |
| ZL B F, Sh | +0.217, -0.444 | +0.217, -0.444 |
| IT2a B F, Sh | +0.414, -0.396 | +0.414, -0.396 |
| IT2a A F (CI) | +0.290 (+0.039 to +0.515) | +0.290 (+0.038 to +0.506) |
| Latin plants read as intended (margin, form) | 0, 0 of 10 | 0, 0 of 10 |
| Latin margin plant tally: not scored / undecided | 7 / 3 | 8 / 2 (Monte Carlo) |
| Latin form plant tally: not scored / undecided | 9 / 1 | 9 / 1 |
| no plant, not scored | 10 | 10 |
| Controls | FAIL | FAIL |
| Overall B call | control-failed | control-failed |

Exploratory, B (same exact counts): ZL N +0.37 (1348), FF -0.19 (64), SF -0.48 (212); IT2a N +0.53 (1359), FF -0.15 (76), SF -0.43 (204).
Shuffled-word plants found in B: own 7 to 9 of 10 per cell, logged 6 to 9. F451's "6 to 9" holds for B only; A's margin and form plants are
found 1 and 1 (ZL) and 5 and 1 (IT2a) of 10 in the log, 2 and 1, 2 and 2 in the recount.

Calls that depend on Monte Carlo draws: the margin and form tallies (each pour's reading depends on the plant draws and the 2000
page resamples) and every interval end. The control call needs 8 of 10 readings that never occurred (0 found in both runs, with room
to spare), so it does not hinge on a draw. The count tolerance at n = 10 is loose (about 9); the calls and tallies are the stronger check.
Largest exploratory gap: ZL B shuffled SF mean, logged -0.32, own +0.21 (2.6 SD of own run spread; 48 control means have RMS z 1.03).

## Loader
Letters inside `{...}` are kept by the reviewed loader. The logged values reproduce with them kept, not deleted. Deleting them
(`run_delete`, `checks_delete.csv`) changes ZL cells (A 743 / 87 / 15, B 1350 / 187 / 43) and fails 89 of 182 deciding checks, so the loader
as logged is the committed one. IT2a has no braces and is unchanged. The committed loader's values are the table above.

## Unstated steps (plan defects, not failing checks)
My first pass from the reports alone (`blind_counts.csv`) gave ZL B N 1983, FF 246, SF 220 against 1348 / 64 / 212: the reports do not
say which lines count. The steps below were taken from the reviewed code; `sensitivity.csv` shows the effect of the last two.

| # | Step | Reviewed convention | Effect if left open |
|---|---|---|---|
| 1 | Pages and loci | folios `f\d+[rv]\d?` with `$L=A` or `B`; locus types `P` plus one letter | other loci and fRos excluded |
| 2 | Paragraph bounds | `<%>` or `@` opens, `<$>` closes, a page change closes; single-line paragraphs dropped | first-line rule |
| 3 | "Non-first" lines | N and F exclude paragraph-first lines | with them, ZL B N 1787 vs 1348 |
| 4 | Drawing gaps | lines with `<->` dropped whole; `<~>` removed, joining the words | with gap lines, ZL B N 1481 |
| 5 | Word breaks | `.` and `,` both split | none on counts |
| 6 | Readable word | only `[a-z]+`; any `?`, `@NNN;`, apostrophe is unreadable; last word readable; 3+ readable words; one readable middle word | blind counts 1983 |
| 7 | `[a:b]` and `{..}` | first alternative; brace letters kept | see Loader |
| 8 | Glyph units | cth ckh cph cfh ch sh one unit; apostrophes make a word unreadable | |
| 9 | Fill | EVA characters plus spaces over the median of the page's non-final lines in the layout (gap lines included) | |
| 10 | "Full" final threshold | T418c: fill >= .9; T418c2: >= .85; between .6 and the threshold dropped | ZL B FF 43 (.9), 64 (.85), 231 (> .6) |
| 11 | F weighting | strata 3 to 8+ readable words; only strata with 10+ full lines; "short (matched)" counts short lines in those strata | |
| 12 | Intervals | percentile, 2000 draws, pages as units (T418c: pages of full and short lines; T418c2: per group) | |
| 13 | Latin pours | Latin Bible, accents stripped, w to uu, j to i, k to c; 10 pours at offsets len/10 over all ZL lines; margin plant .2 on non-final lines, form plant on all, word two letters shorter, last word 4+ letters | |
| 14 | T418c2 shuffle and plant | words shuffled across eligible slots within page and layout; plant p .3, word two units shorter from the same page; recovered if planted CIs above 0 and others include 0 | |
| 15 | Own seeds and plant spread | my seeds differ; plant-pour F and Sh compared to the mean and SD of 40 own plant draws | |

## Files
`plan.md` (tolerances, written before counting), `blind_counts.csv`, `checks.csv` (failing cases would list `file:line`; none),
`run1/`, `run2/` (identical), `run_delete/`, `sensitivity.csv`, scripts `scripts/t1464_*`.

## Open leads
* The reports should state steps 1 to 4, 6, 9 and 10; a recount from them alone cannot give the cell sizes.
* T418c's strata weighting leaves ZL A and IT2a A short cells at 88 and 81 lines; A is descriptive there.
* F758's D statistic checks the same direction on a registered rule (T667); nothing here bears on that.
