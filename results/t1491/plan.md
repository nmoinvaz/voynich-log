## T1491 plan: does an independent recount reproduce T592's split share by sample size?

Fixed before any count. Written from results/t592/ (report, plan, controls), the T592/T581/T590/T252 task rows,
results/t252.md and F664 only. No t592/t252 script or import is read or run before the counts are committed.
Inputs read as data: `dl/ivtff/ZL3b-n.txt`; results/t581/{A,B}_seed910..914.{lines.jsonl,layout.json};
results/t590/{A,B}_seed950..954.{lines.jsonl,layout.json}; results/t590/pages.json (page list and word counts per
page of Voynich A and B). results/t581 and t590 verdict.json / voynich.json are used only in the control.
Solver: not used. Python standard library only.

### Hypothesis

T592's printed split shares by sample size, slopes, calls and controls follow from its stated rule, recomputed
independently.

### Definition (from results/t252.md and T592's plan, as written there)

Words are tuples of glyph units. Common types: count >= 5 in the sample (absolute). One-off types: count == 1.
Split share = one-off types that cut at some point into two common types / one-off types. A cut leaves both parts
non-empty, so a one-off must have >= 2 glyphs.

### Samples (as T592's plan states)

- Sizes 1,000, 2,000, 4,000, 8,000 words and the whole section. Whole pages; a sample stops at the first page that
  brings it to the size or over.
- Page order: from the section's first page (order of results/t590/pages.json).
- Random: 20 draws; a fresh `random.Random(592)` per text shuffles the page-index list 20 times in turn; one draw's
  sizes are nested; texts of one section share the page orders. If this literal reading does not reproduce the
  printed values, it is a plan defect, listed, not a failure.
- Model texts: pages cut from `layout.json` (page -> paragraph -> words per line) over `lines.jsonl`.
- Curve of a model set: median over its 5 seeds of each seed's median over 20 draws (page order: median over seeds).
- Size-dependent: |value at 4,000 - whole| > 25% of whole. Slope: least squares of share (points) on log2(words),
  five sizes, the whole section at its word count. Ratio: set slope / Voynich slope of the same section.

### Unstated steps (parse) and how they are settled

The report does not say which loci are running text, how `,` `<->` `<~>` `[a:b]` `{..}` `'` `?` `@NNN;` are read,
or whether the original loader deleted letters inside `{..}`. Rule: try the conventions below in the listed
order (first listed = my reading of the task notes: P-type loci only; `.` splits; `,` splits; drawing gaps `<->`
`<~>` split; `[a:b]` takes a; `{..}` deleted; `'` deleted; words with `?` or `@..;` dropped; units cth ckh cph
cfh ch sh) and take the first whose per-page word counts equal results/t590/pages.json for all 196 pages and whose
whole-section hapax counts and shares equal T252's table (2,199 / 33.2%, 3,229 / 41.2%). The nearest convention that
does reproduce is judged under; a convention found this way is calibrated to the target's whole-section anchors and
is so labeled. Every axis tried goes into the unstated-steps table in README.md with its effect. If the logged
values reproduce only with the loader as it ran when logged (`{..}` letters deleted, before T796 kept them), I
judge under it and report the committed-loader reading (`{..}` letters kept) beside it.

### Tolerances (written before any count)

| Value | Kind | Match rule |
|---|---|---|
| Whole-section split share, hapax counts, word counts (Voynich A, B; 22 texts) | exact | equal to the last printed digit (share to 0.01 point for the 22 texts in controls.md, 0.1 for the T592 table) |
| Page-order values (Voynich, model medians over seeds) | exact, no draws | equal to the last printed digit |
| Random-page values (median over 20 draws; model: median over seeds of draw medians) | draws | own value within 4*sqrt(SE_t^2 + SE_o^2) + 0.05 points of the target, SE_o = 1.2533 * sd(own draw values) / sqrt(20) (sd over the 20 draws for the Voynich; over all 100 seed x draw values for a set, since the 20 page orders are shared by seeds); SE_t = SE_o * sqrt(20/20), target draws = 20 as the task row says |
| Slope per doubling | derived | within 4*sqrt(2)*SE_slope + 0.05, SE_slope = sqrt(sum_i w_i^2 SE_i^2), w_i = (x_i - xbar)/Sxx, SE_i from the five curve SEs (whole section: 0) |
| Size-dependent call | call | same yes/no for the random curve; page-order call reported beside it |
| Control 1 (whole equals recorded, 22 texts) | exact | |value - recorded| < 5e-5 (recorded to 2 decimals in percent); ties for the 4 digits in controls.md |
| Control 2 (shuffle within pages) | exact by construction | equal to 1e-12 in page order and in every draw; the share depends only on counts, so no draw can decide it and the exact rule applies |

Where a share sits at 0 or 1, or at the floor, the pooled SE rule of the task is used; none is expected here.
Hash seeds: the share depends only on counts, not on set or dict order. Check: run with PYTHONHASHSEED 0 to 4 and
compare outputs byte for byte.

### Deciding rows and exploratory rows

Deciding:
1. Whole-section split share and hapax and word counts, Voynich A and B (T252/T592).
2. Control 1 on 22 texts; control 2.
3. Voynich A and B page-order values at 1,000, 2,000, 4,000, 8,000 words.
4. Voynich A and B random-page values at the four sizes; T581 A and B random-page values at the four sizes and
   whole (medians, as in the hypothesis).
5. Slopes: Voynich A and B (7.3), the four model sets (6.6 to 10.5 as F664 prints; the task row says "to 10": noted).
6. Size-dependent calls for the six texts or sets (T581 A/B, T590 A/B, Voynich A/B).

Exploratory (checked, do not decide): T590 value cells and page-order cells of the model sets, ranges, 4,000-vs-whole
percentages, ratios over the Voynich, crossings (interpolated, rough by the report's own words), common/one-off
count table, and the report's reading of why the share depends on size.

### Verdict rule

supported if every deciding value matches and the control outcomes and the calls follow; refuted if one fails under
that reading, with a concrete case; undecided if a check cannot run. Every failing case goes into checks.csv as
file:line (the line of the printed table or sentence in results/t592/t592.md or the task row).
