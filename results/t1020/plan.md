# T1020 plan: independent recount of T921's Currier B and A bursts

Written before any window or type count. Inputs read so far: tasks.csv row T921 (the rule), results/t921/README.md,
the ivtff files' headers and locus/markup survey (no counts). Not read yet: results/t921/plan.md and scripts/t921*.py.

## Hypothesis
T921's reported values follow from its stated rule when recomputed without its code:
X_common .85 (ZL3b-B) and .92 (IT2a-B); X_rare .13 and .12; S -.72 and -.80; A: S -.45 (ZL3b) and -.43 (IT2a);
words 23,000 / 22,700 (B), 11,100 / 11,000 (A).

## Rule recomputed (from the T921 row)
1. ZL3b-n and IT2a-n text in page order; A or B from each page header `$L`; one stream per language.
2. Cut into 100-word windows; the partial last window is dropped.
3. Rank types in the cell by count. Common band = ranks 1-20, rare band = ranks 101-300.
4. Per type, Fano factor = variance / mean of its window counts.
5. X_band = mean Fano over the band / mean over shuffles of the same band mean - 1.
6. S = X_rare - X_common.
Standard library only. Manuscript only. No Bible stretches, no verdict on natural-ness.

## Exact null
For a type with n tokens in N = W*100 words, a random partition into W windows of 100 gives
E[Fano] = (1 - n/N) * (N - 100) / (N - 1) when observed and null both use population variance (ddof 0).
This is the exact mean over shuffles; no Monte Carlo is needed for any X or S. As a check on the formula only,
a 200-shuffle run (seed fixed, informational) is compared with it for one cell. No call depends on draws.

## Parse steps the stated rule leaves open (my reading, fixed now)
| # | Step | Primary reading (P) | Sensitivity variants |
|---|---|---|---|
| 1 | Loci that count as running text | locus type letter P (paragraph) only | all loci |
| 2 | Page order | file order | folio-name sort |
| 3 | Pages without `$L` | dropped | - |
| 4 | Markup `<!..>`, `<%>`, `<$>`, other `<..>` | removed | - |
| 5 | `[a:b]` | first alternative a | second alternative b |
| 6 | `{..}` | braces removed, content kept | - |
| 7 | Apostrophe `'` | removed | kept |
| 8 | `@NNN;` | kept as one glyph | removed |
| 9 | comma | word separator | joined |
| 10 | `<->` and `<~>` | word separator | joined |
| 11 | Words with `?` | kept as their own types | dropped |
| 12 | Type ranking base | retained words (after dropping the partial window) | all words |
| 13 | Rank ties | count desc, then first appearance | alphabetical |
| 14 | Fano variance | population (ddof 0), null likewise | sample (ddof 1) with ddof-1 null |
| 15 | Glyph units (cth, ckh, cph, cfh, ch, sh) | none: types are whole strings, so units do not change identity | - |
| 16 | fRos / Bible rows | not used | - |

Each variant changes one step from P. After the primary run I read the reviewed plan and code, record their convention
for every row, and rerun under it. The numbers are judged under the reviewed convention (task notes). A step the
reviewed plan leaves unstated is a plan defect, listed in the README, not a failing check.

## Decision rule
- supported: under the reviewed convention, window counts and type counts reproduce exactly and every X and S in
  all four cells matches T921's to 2 decimals (rounding half away from zero on the unrounded value; a value within
  .005 of a rounding edge is flagged, not failed).
- refuted: one of those fails under that reading; the README gives the cell, quantity and both values, with the
  `file:line` of the T921 value and of my value.
- undecided: a check cannot run (for example, convention cannot be recovered).
- Favoring: a match of all 8 X values, 4 S values and 4 word and window counts across two independent transcriptions
  would be unlikely by chance. The alternative (numbers do not follow) predicts a mismatch in at least one cell.
- Primary-reading results that differ from the reviewed convention are reported as sensitivity, not as the verdict.

## Checks written to checks.csv
window count, word count, type count, per-band mean Fano (observed and null), X_common, X_rare, S, per cell;
plus determinism (two runs byte-identical) and the shuffle cross-check of the exact null.

## Controls
- Toy text with a planted burst type: Fano and exact null match a 2,000-shuffle estimate to 2 decimals.
- Tokeniser unit cases on lines seen in the files (comma, `[a:b]`, `{..}`, `<->`).
If a control fails, no manuscript number is scored.
