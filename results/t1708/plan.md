# T1708 · Independent recount of T841 (adjacent interior line totals)

Hypothesis: T841's values (F930) follow from T841's stated rule when recomputed
by a runner who did not write T841. Review only. Python standard library.

Written from T841's README, plan and task row only. No t841 script was opened
before the counts in `blind.csv` were saved. This plan is not committed (the
task agent has no commit rights); its sha256 is recorded in `checks.csv`.

## Rule rebuilt

1. Loaders: ZL3b-n and IT2a-n separately (`DL/ivtff`). Page map A/B from ZL3b
   `$L=` page headers, applied to both readings by page id.
2. Lines: locus lines `<page.n,Xtype>` whose type starts with `P`. A non-P line,
   a page change, a `<%>` start mark, or a line ending in `<$>` ends the
   running paragraph (explicit mode, marks read from each reading's own text).
3. Interior = drop first and last line. Keep a paragraph with at least four
   interior lines, all with at least one glyph. Never bridge a break.
4. Glyphs per line ignoring spaces (primary convention, see unstated steps).
5. S = pooled mean of |difference| over adjacent interior pairs. Exact null
   mean = sum over paragraphs of (2/n) x (sum of all unordered pair differences),
   divided by the pair total (Fractions). Reduction = 100 (1 - S / null).
6. Shuffle null: 9,999 independent within-paragraph shuffles of interior
   lengths, integer sums, lower tail including ties, p = (1 + hits) / 10,000.
7. Gate: per paragraph, sorted interior totals assigned to ranks of AR(1)
   normal scores (rho 0 negative, .35 plant), 100 trials per arm and reading,
   999 shuffles per trial, called if p <= .05. Bars: plants >= 80, negatives
   <= 10. Own seeds (strings via `random.Random`), not T841's.
8. Toy: exhaust permutations of a tied multiset against the exact mean;
   reversal invariance; page and mark breaks; empty-interior rejection.

## Unstated steps (primary convention, fixed now)

| Step | Primary convention |
|---|---|
| Glyph units | `cth ckh cph cfh ch sh` one glyph each; every other character one glyph |
| `[a:b]` (ZL) | first alternative |
| `{...}` | braces dropped, letters kept and tokenized |
| Apostrophe | dropped |
| `@NNN;` | one glyph |
| `?` | one glyph |
| Comma, `.`, `-`, space | no glyph |
| `<->`, `<~>`, `<!...>`, `<%>`, `<$>` | no glyph |
| Paragraph marks | text marks `<%>` and `<$>`; locus markers `@ * + =` not used |
| Non-P line between P lines | breaks the paragraph |
| fRos | no special case (page header `<fRos>` is `$L=B`); no eligible paragraph there |
| Short paragraph | fewer than 4 interior lines; empty-interior count only among paragraphs with >= 4 |

Sensitivity variants run beside the primary (counts only, no draws):
braces and their letters deleted; `[a:b]` second alternative; locus-marker
paragraphs. If the primary fails and the reviewed code (read after the counts)
uses one of these, the numbers are judged under that convention and the table
says so.

## Tolerances (fixed before any count)

Deciding rows: the pooled ZL and IT2a rows (paragraphs, pairs, S, exact null
mean, reduction, p), the A and B reductions (exact, no draws, listed in the
task hypothesis), the omitted-paragraph counts, the gate counts and bar
outcomes, and the call (p <= .05 in both readings supports).

| Value | Match rule |
|---|---|
| Paragraph, pair, omitted counts | exact |
| S, exact null mean | equal at 3 decimals |
| Reduction | equal at 2 decimals of percent (A, B at 1 decimal as in the hypothesis, also checked at 2) |
| Shuffle p (9,999 draws each; T841 plan states 9,999) | |p_t - p_o| <= 4 sqrt(SE_t^2 + SE_o^2) + .00005. At the floor (hits 0) or 1, each SE = sqrt(pbar (1-pbar) / n), pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2) |
| Gate call counts (of 100) | |k_t - k_o| <= 4 sqrt(SE_t^2 + SE_o^2) + .5, SE = sqrt(100 p (1-p)), p = k/100; at 0 or 100 use the pooled pbar over (hits + 1) / (200 + 2) |
| Gate outcome | plants >= 80 and negatives <= 10 in each reading |
| Toy checks | all pass |

Hash order: all containers are lists or sorted; no value depends on set or
dict order. Checked by running with PYTHONHASHSEED 0 and 3 and comparing bytes.
Control gate runs before scoring; a failed control means no scoring.

## Addendum (written after blind.csv, before the reviewed code was read)

`blind.csv` holds the values under the primary conventions above. They failed on
paragraph and pair counts. Only after saving it were `scripts/t841_gate.py`,
`t794_paragraphs.py`, `t442_ivtff.py` and `t832_gate.py` read. Tolerances above
are unchanged. The variants `nonp_skipped`, `apostrophe_glyph`, `numeric_pages`,
`reviewed` and `reviewed_braces_deleted` were added to the inventory after
reading and are labeled exploratory. `checks.csv` judges the `reviewed`
convention (the reviewed code's, per the task rule) with the same tolerances.
The gate and the draws were rerun under it; the primary-convention gate and
draws are kept as `blind_gate.csv`, `blind_trials.csv`, `blind_draws.csv`.
