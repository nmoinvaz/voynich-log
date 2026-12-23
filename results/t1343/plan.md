# T1343 plan: independent recount of T630 (issue #946)

Written and pushed before any count. Python 3.10.0 standard library, one process, below-normal
priority. Data: ZL3b-n.txt from `voynich-log/dl/ivtff`. Solver at 73d38a1c (not used).

## Sources

Read before the blind pass: T630's `t630.md`, `plan.md`, `controls.md`, its task row, F713,
issue #946 and #239 (body and closing comment). No script, `.json` or `.log` of T630 or T612 is
opened before the blind counts are pushed. My handover notes from earlier recounts describe
shared IVTFF loaders, so the blind pass is not fully blind.

## Blind conventions (my choice where the sources are silent)

1. Lines: P loci on pages with `$L` = A or B, every page name accepted.
2. Paragraph: opens at `<%>` or at a new page, closes at `<$>`.
3. Cleaning: drop `<!..>` comments and inline tags, `<->` and `<~>` split words, `[a:b]` reads a,
   braces dropped with letters kept, apostrophes dropped, words split on `.` and `,`.
4. Opening: first glyph of the first word; glyph = `cth|ckh|cph|cfh|ch|sh|[a-z]`. A line whose
   first word does not start with one has no opening and forms no pair.
5. Lag-k pair: lines i and i+k of one paragraph, both with openings.
6. Shuffle null: openings permuted within page, 2,000 draws, Random(630). O/E = observed same
   pairs over the mean same pairs of the draws.
7. Chain null: per illustration section `$I` and language, first-order table from inside-paragraph
   lag-1 pairs; sections under 150 such pairs are pooled. Paragraph first lines are drawn from the
   group's paragraph first openings; an unseen state draws from all the group's openings.
   1,000 draws, Random(6301), on the real page layout.
8. Chain draw O/E = its same lag-2 pairs over its own exact within-page shuffle expectation.
9. p95 = sorted draws at index floor(0.95 N). "Above" is strictly greater.

A second pass adopts the reviewed code's conventions for every unstated step. It is judged, and
each change is listed in the unstated-steps table.

## Deciding rows (A and B)

| Row | Value | T630 A | T630 B | Test |
|---|---|---:|---:|---|
| D1 | lag-2 inside pairs | 1089 | 1511 | exact |
| D2 | lag-2 O/E | 1.178 | 1.113 | tolerance |
| D3 | chain mean O/E | 1.271 | 1.018 | tolerance |
| D4 | chain p95 O/E | 1.419 | 1.135 | tolerance |
| D5 | lag-2 O/E above chain p95 | no | no | same call, so "refuted" |

F713's rounded figures (1.18, 1.11, 1.42, 1.14) must be the roundings of D2 and D4 as T630 prints
them.

## Tolerance for D2 to D4

4 * sqrt(SE_target^2 + SE_own^2) + 0.0005. No SE is reported, and own draws equal target draws
(2,000 shuffle, 1,000 chain), so SE_target = SE_own and the bar is 4 * sqrt(2) * SE_own + 0.0005.

- D2: SE_own = O/E * sd(draw pairs) / (mean pairs * sqrt(2000)).
- D3: SE_own = sd(draw O/E) / sqrt(1000).
- D4: SE_own = (q(.95 + h) - q(.95 - h)) / 2, h = sqrt(.95 * .05 / 1000), q = order statistic of
  the own draws.

## Not deciding

Lags 1, 3 and 4; shuffle and chain 95% bands; same-page adjacent pairs (1443 A, 2384 B) and lag-1
inside pairs (1323, 1988) as parse checks; section rows. The planted control is out of scope.
Cycles and the false-alarm controls are not recounted.

Diagnostics only: exact shuffle expectation beside D2, and the spread of D4 and D5 over more seeds.

## Verdict

supported if D1 to D5 all hold under the judged pass; refuted if one fails, with a concrete case;
undecided if a check cannot run.
