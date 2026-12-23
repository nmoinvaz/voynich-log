# T1682 · Independent recount of T1667 (#1285)

**Verdict: supported.** T1667's logged values follow from its stated rule. Every deciding
value matches within the tolerance fixed in `plan.md`, the three gates pass, and the call
(refuted: both upper bounds below 1.5) follows. No check fails under the reviewed code's loader.

Under a loader built only from the reports, two exact counts missed by 2 (turn pairs 3236
and 3264 against 3234 and 3262). The cause is a paragraph-start rule the reports leave unstated
(see the table). It is a plan defect, not a failing check.

Reviewer independence: the recount was written from the reports; no t1665 or t1667 script was
supplied here (so none was read); `t404_split_words.py` and its imports were read only after
`blind.csv` was saved.

## Deciding values (final run, reviewed loader convention)

Tolerances are in `plan.md`. Counts of copies are compared as shares; the tolerance column of
`checks.csv` is in copies.

| Row | ZL3b target / mine | IT2a target / mine | Result |
|---|---|---|---|
| Paragraph lines | 4024 / 4024 | 4023 / 4023 | exact |
| Pages with a pair | 196 / 196 | 196 / 196 | exact |
| Turn pairs | 3234 / 3234 | 3262 / 3262 | exact |
| Inner pairs | 22220 / 22220 | 21889 / 21889 | exact |
| Turn repeats | 6 / 6 | 8 / 8 | exact |
| Inner repeats | 246 / 246 | 250 / 250 | exact |
| E turn | 10.1 / 10.02 | 9.4 / 9.31 | within tolerance (0.43, 0.42) |
| E inner | 201.7 / 201.10 | 197.3 / 196.89 | within tolerance (1.8, 1.8) |
| Turn O/E | 0.59 / 0.5989 | 0.86 / 0.8593 | within tolerance |
| Inner O/E | 1.22 / 1.2232 | 1.27 / 1.2698 | within tolerance |
| R | 0.49 / 0.4896 | 0.68 / 0.6768 | within tolerance |
| R lower bound | 0.09 / 0.0913 | 0.24 / 0.2359 | within tolerance (0.096, 0.112) |
| R upper bound | 1.11 / 1.1134 | 1.30 / 1.3079 | within tolerance (0.172, 0.179) |
| Turn repeats at the inner rate | 12.3 / 12.26 | 11.8 / 11.82 | within tolerance |
| Latin planted, lower bound above 1 (bar 18) | 20/20 / 20/20 | 20/20 / 20/20 | pass |
| Latin plain, lower bound above 1 (amended bar at most 2) | 1/20 / 2/20 | 1/20 / 1/20 | pass |
| Forecast planted (bar 194) | 200/200 / 200/200 | 200/200 / 200/200 | pass |
| Call | refuted | refuted | follows |

Notes on the rows:

- **E, O/E and R.** T1667's README says E is the mean of 1,000 draws from the exact page
  distribution, so these rows are judged by the draw rule. Mine is the exact expectation. All
  four E values sit above the exact ones by 0.8 to 1.3 standard errors. Read under the exact-digit
  rule, ZL3b's turn O/E would be 0.60 (not 0.59). T1667's script was not supplied, so whether its
  E is a draw mean or exact is unconfirmed.
- **Bounds.** Percentile bounds of 1,000 resamples move between seeds: the standard deviation over
  20 seeds is 0.016 to 0.029. Over those 20 seeds the ZL3b upper bound averages 1.04 and the
  IT2a one 1.29. Both are below 1.5 by more than 7 standard deviations.
- **ZL3b plain arm.** 2 of 20 copies, against the bar of at most 2. It passes at the edge. The
  blind run also gave 2. One more copy would flip the gate. With 0/0 read as R = 0 it is 0/20.
- **Hash seeds.** Nothing depends on set or dict order. `counts.json` is byte-identical over
  hash seeds 0 to 4. The full runs (`run1`, `run2`, seeds 0 and 3) are byte-identical, as are the
  blind runs.

## Not deciding (all within tolerance)

| | ZL3b target / mine | IT2a target / mine |
|---|---|---|
| R, Currier A | 0.29 [0.00, 0.78] / 0.29 [0.00, 0.78] | 0.52 [0.12, 1.08] / 0.52 [0.12, 1.08] |
| R, Currier B | 0.73 [0.00, 1.96] / 0.74 [0.00, 2.00] | 0.91 [0.00, 2.24] / 0.92 [0.00, 2.27] |
| R, literal inner null | 0.87 [0.17, 1.99] / 0.88 [0.17, 2.01] | 1.23 [0.42, 2.38] / 1.23 [0.42, 2.39] |
| Plain arm, interval includes 1 (issue's first bar, 18 needed) | 19 / 14 | 17 / 17 |
| Plain arm, 0/0 as R = 0, lower bound above 1 | 0 / 0 | 0 / 0 |
| R = 1, upper bound below 1.5, shuffled manuscript (of 200) | 73 / 78 | 70 / 69 |
| R = 1, upper bound below 1.5, plain Latin (of 200) | 30 / 29 | 41 / 37 |

- The turn repeats and their loci match exactly: 6 in ZL3b, 8 in IT2a (nine distinct loci,
  `f6r.3` through `f90r2.5`).
- Under the issue's first plain-arm bar (interval includes 1 in at least 18 of 20), my counts
  also fail: ZL3b 14, IT2a 17. T1667 reports the same failure for IT2a (17) and a pass for ZL3b
  (19). The ZL3b count is a draw-based value and sits inside the tolerance, so the two do not
  disagree by the rule, but the first bar is not a stable gate. The amended bar is the one the
  call rests on.

## Unstated steps

Taken from `t328_gap_junction.lines` (T404's loader, which T1665 builds on), read after
`blind.csv`. "Blind" is what I did before reading it.

| Step | Left open in | Blind | Reviewed convention (applied) | Effect |
|---|---|---|---|---|
| Paragraph start | T1665 plan: "paragraph-first" | `<%>` in the line's text | `<%>` or locus marker `@` | 3236 / 3264 turns blind; 3234 / 3262 reviewed. R 0.4868 to 0.4896 (ZL3b), 0.6771 to 0.6768 (IT2a) |
| Paragraph end | same | `<$>` | `<$>` only | none; locus `=` and `*` not used (taking locus markers for both ends gives 3197 / 3224 turns) |
| fRos | T1665 plan names it | left out | left out (header pattern does not match it) | with it, ZL3b has 4035 lines |
| Letters inside `{...}` | T1665 plan: "contents kept" | kept | kept | deleting them gives ZL3b 22308 inner and 3253 turns, which do not reproduce; the logged values come from the committed loader, not an older one |
| `<!...>` before `<%>` (e.g. `<!N><%>`) | not stated | comment removed first | `"<%>" in text` | none |
| Turn pairs across a non-paragraph line (37 per transcription, f49v, f75v, f76r and others) | "adjacent in the loader's list" | kept | kept | none |
| Page language | T404: `$L=A` or `B` | same | same | none |
| Latin text and clean | T1665 plan: "T404's pour" | letters of `<seg>` text, `w`→`uu`, `j`→`i`, `k`→`c` | same (`t231.clean`), 534,301 words | blind used plain letters; the counts are the same in kind |
| Pour of unreadable slots | T1665 plan: "stay unreadable" | consume no Latin word | not checked (no t1665 script) | stream offset only |
| Plant choice and seeds | T1667 plan: seeds named | `random.sample`, my seeds | not checked | draw-based; counts within tolerance |
| E: exact or draw mean | T1667 README says draws | exact | not checked | see note above |
| Bootstrap sampling | T1667 plan: seed, 26th and 975th | `random.choices`, sorted[25], sorted[974] | not checked | draw-based; bounds within tolerance |
| Inner pool with a single pair on the page | T1667 plan: "pair itself" | p = 1 if equal else 0 | not checked | not counted |
| Shuffled-manuscript forecast copies | T1667 plan | first words shuffled among non-paragraph-first lines, inner words among inner slots, per page | not checked | non-deciding |

The first row is the plan defect: the T1665 and T1667 plans say "paragraph-first" and never
say that a locus marker `@` counts as a start. Anyone who rebuilds from the reports alone gets
3236 and 3264 turn pairs and a slightly different E.

## What would change the verdict

- A T1667 script that prints E from a different null than the exact page distribution. The
  logged E values lie 0.8 to 1.3 standard errors above the exact ones, all in one direction.
  That is not significant, but one direction in four rows is worth a look when that script is
  available.
- The plain-arm gate for ZL3b sits at its bar in my run (2 of 20).

## Files

- `plan.md`: tolerances and rows, fixed before any count; order of work.
- `blind.csv`, `blind_run1/`, `blind_run2/`: values from the report-only loader
  (`scripts/t1682_recount_blind.py`).
- `checks_all.csv`: final comparison, 69 rows, all pass. `checks.csv`: blind and final rows,
  with `location` (file:line) for every failing row (two, both blind: turn pairs,
  `results/t1667/README.md:32`).
- `run1/`, `run2/`: final outputs (`counts.json`, `controls_*.json`, `forecast_*.json`).
- `scripts/t1682_recount.py`, `scripts/t1682_blind.py`, `scripts/t1682_checks.py`,
  `scripts/t1682_run.sh`, `scripts/t1682_recount_blind.py`.

## Commands

| Command | Result |
|---|---|
| `sh scripts/t1682_run.sh results/t1682/blind_run1 0`, then `... blind_run2 3` (blind script) | `cmp` identical, 5 of 5 files |
| `sh scripts/t1682_run.sh results/t1682/run1 0`, then `... run2 3` | `cmp` identical, 5 of 5 files |
| `counts` over `PYTHONHASHSEED` 0 to 4 | identical |
| `python3 -I -B scripts/t1682_blind.py results/t1682/run1 results/t1682/checks_all.csv` | 69 of 69 pass |
