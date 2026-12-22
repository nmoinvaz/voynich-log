# T750 plan: is the long final-line excess of doubtful marks beyond line length?

[Issue 353](https://github.com/nmoinvaz/voynich-log/issues/353). Exploratory, manuscript statistics. Committed before any ratio under the new exchange. Code: `scripts/t750_length.py`, runner `scripts/t750_run.sh`.

## Data

T746's frame unchanged (`t746_long.build` on T740's and T735's code): ZL3b-n primary, GC2a-n beside, the same pages, lines, usable gaps, marks, paragraph positions and long split. A line is long if its word count is at or above the median of its page's lines with a usable gap. Long final totals must equal T740's (ZL 752 gaps and 90 marks; GC 1216 and 133) or the run stops.

## Exchange and statistic

Each line falls in a band by its count of usable gaps: 1-4, 5-7, 8-10, 11 or more. A stratum is the lines of one band on one page. Marks are exchanged among the usable gaps of a stratum, never across strata. With M marks among N gaps in a stratum, a group holding Ng of them expects M Ng / N there. The statistic is the observed marks on long final lines over the sum of these expectations. It is checked by 10,000 exchanges per stratum (`Random(750)`, restarted per reading) against a pooled simulated mean within six Monte Carlo standard errors. The interval is the 2.5th and 97.5th percentiles of 2,000 whole-page resamples (`Random(750)`).

## Gate (committed first)

Per reading, 20 copies. Exchange each stratum's marks, then mark each still-unmarked long final gap with probability .3 r / (1 - r), r the stratum's mark rate, so that long final lines' per-gap rate is raised by 1.3. Recompute the expectations from the raised stratum totals. A copy is detected when the ratio's interval lies above 1. A reading is testable if at least 16 copies are detected; the task is untestable if either is not, and then no ratio is computed. 20 unraised copies per reading show how often the test fires by itself. The gate uses stratum mark totals and gap counts only.

The raised marks also enter the expectation, so the ratio a copy shows is below 1.3. The gate reports the mean ratio of the raised copies. A and B pages get their own gate counts, which decide nothing.

A stratum whose gaps all belong to long final lines adds the same number to observed and expected. It pulls the ratio toward 1 without changing which side of 1 it falls on.

## Decision (all pages)

- Beyond length: both readings' intervals lie above 1.
- Length only: both include 1.
- Otherwise mixed.

## Beside (no decision)

- Long middle and long first lines under the same exchange.
- Currier A and B pages (T735's `subset`).
- The ratio by band.
- The ratio over movable strata only, those where long final lines share the stratum with other lines.
- How well the bands match length: mean usable gaps of long final lines against the other lines of their strata.
- The page exchange recomputed with the same code must give T746's 1.447 and 1.434.

## Checks

`fixture` covers the bands, strata, expectation by enumeration, that no mark leaves its stratum, the decision boundaries and the gate (a raise on synthetic pages is detected at least 16 of 20, an unraised copy at most 3, and a raise on lines alone in their band never). Five planted faults (`--mutate=bands`, `expect`, `pooled`, `edge`, `noraise`) each fail it.
