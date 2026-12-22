# T746 plan: do all long lines carry extra doubtful marks per gap, or only paragraph-final ones?

[Issue 349](https://github.com/nmoinvaz/voynich-log/issues/349). Exploratory, manuscript statistics. Committed before any long-middle or long-first ratio. Code: `scripts/t746_long.py`, runner `scripts/t746_run.sh`.

## Data

T740's inputs unchanged, through T735's `read`: ZL3b-n primary, GC2a-n beside, the same pages, lines, usable gaps and marks. A line is long if its word count is at or above the median word count of the page's lines that have a usable gap (T740's split). Positions: final (Final, not First), middle, first (First, not Final). Single-line paragraphs belong to no group; their gaps stay in the page pool. Short lines of every position also stay in the pool. The builder records each line's gap marks in order, so a gap's place in its line is known. Long final totals must equal T740's (ZL 752 gaps and 90 marks; GC 1216 and 133) or the run stops.

## Statistic

Groups: long final, long middle, long first. For each page, M marks sit among N usable gaps; a group with Ng gaps expects M Ng / N marks (hypergeometric mean), checked by 10,000 exchanges per page (`Random(746)`, restarted per reading) against a pooled simulated mean within six Monte Carlo standard errors. A group's ratio is observed marks over the sum of those expectations. The difference of interest is the long final ratio minus the long middle ratio. Intervals come from 2,000 whole-page resamples (`Random(746)`); each draw recomputes the ratios from the same resampled pages, so the difference is paired. Intervals use the 2.5th and 97.5th percentiles; draws where a ratio is undefined are dropped and counted.

## Gate (committed first)

Per reading, 20 copies: place each page's observed marks uniformly among its usable gaps, then mark each still-unmarked long final gap with probability .3 r / (1 - r), r the page's mark rate, so that long final lines' per-gap rate is raised by 1.3. Recompute page expectations from the raised page totals and the paired difference interval. A copy is detected when the difference's lower end is above 0. A reading is testable if at least 16 of 20 copies are detected; the task is untestable if either reading is not, and then no long-middle or long-first ratio is computed. As a control, 20 copies with no raise per reading show how often the same test fires. The gate uses page mark totals and gap counts only.

## Decision (pooled, all pages)

- Final-specific: both readings' difference intervals lie above 0.
- Length-general: both include 0, and both readings' long-middle ratio intervals lie above 1 (lower end above 1).
- Otherwise mixed.

## Beside (descriptive, no decision)

The same ratios and differences for Currier A and B pages (T735's `subset`). Mean relative gap position of the marks on long final against long middle lines: a gap's position is i/(n-1) in a line of n gaps (0 first gap, 1 last; .5 when n is 1). The expected mean position under exchange is the page-expectation-weighted mean of the group's gap positions. Report observed and expected means, the excess for each group and the difference of excesses, with paired page intervals. Long final minus long first is also given.

## Checks

`fixture` covers groups, positions, page rows, the expectation by enumeration, paired weighting, the decision boundaries (including an interval ending at 0) and the gate (a raise on synthetic pages is detected at least 16 of 20, an unraised copy at most 3). Four mutations (`expect`, `edge`, `noraise`, `unpaired`) each fail it.

## Outputs

`gate_ZL.json`, `gate_GC.json`, `score_*.json`, `tables.md`, `README.md`, `t746.svg` (one SVG).
