# T702 plan: do line openings pair like neighboring words in a line?

Written before any observed rho, interval, horizontal pair count or verdict. The only observed
quantities computed so far are the eligibility lists in `eligible.json` (expected counts, which
the rule needs to choose pairs).

## Question

T658 found seven directed pairs between the first glyphs of adjacent lines (y above o or d; o, d
or s above q; q above ch or sh). Is the vertical table the same set of first-glyph pairs that
join neighboring words inside a line?

## Data

ZL3b-n is primary and IT2a-n is beside. Paragraphs, lines and words come from the T644 and T658
loader chain (`study.roles.original.T.build`, glyphs from `vx.glyphs`). The script checks that
the first-glyph stream per paragraph equals T658's loader output. Twelve glyph classes, as T658
(`q ch sh o d y s t k p f other`, via `classify`). Pairs are directed.

## Tables

| Table | Observed | Expectation |
|---|---|---|
| Vertical | adjacent first glyphs of lines, unchanged from T658 | T658's exact expectation (first and second lines and the last line fixed, middle lines exchangeable) |
| Horizontal | first glyph of word i to first glyph of word i+1, i from 2 | exact mean over all orders of words 2 onward in each line |
| Junction (beside) | last glyph of word i to first glyph of word i+1, i from 2 | same exact mean |

Words 2 onward means the opener (word 1) is never used. A line with fewer than 3 words adds
nothing. The horizontal and junction expectations are closed forms checked against brute-force
enumeration in the fixture, and against 2,000 simulated shuffles of ZL3b (mean within 5 standard
errors for every eligible pair).

## Eligibility

A pair is eligible in a table if its expected count on ZL3b is at least 5 (T658's floor). The
eligible set is fixed from ZL3b and reused for IT2a. Rho uses pairs eligible in both tables.
ZL3b: vertical 89, horizontal 122, junction 63; both vertical and horizontal 87; both vertical
and junction 48. All seven pairs are eligible in both vertical and horizontal.

## Statistic

Spearman rho (average ranks for ties) between log O/E of the vertical table and log O/E of the
horizontal table over the shared pairs. Cell values are page totals summed over pages, so
O/E is the ratio of summed counts. Interval: 2,000 page-bootstrap draws (pages resampled with
replacement, both tables recomputed from the same draw), 2.5th and 97.5th percentiles. Seed 702,
`numpy.random.default_rng`. Draws where any shared pair has zero expectation are dropped (count
reported).

The seven pairs' horizontal raw p: one-sided upper tail of the observed horizontal count against
10,000 within-line shuffles of words 2 onward (p = (1 + hits) / 10,001). No correction.

## Controls, run first

Both run on ZL3b, 20 trials each, same pairs and horizontal table as the real test.

(a) Synthetic text with the horizontal tie. Per paragraph, the first line keeps its real opener.
Each later opener is drawn from the opener above with weight (marginal of later openers) times
(O/E of the horizontal first-glyph table, each count plus .5) raised to the exponent s. s is fitted
by bisection on 0 to 8 (14 steps, mean of 3 draws) so the opening MI (adjacent opener pairs)
equals the manuscript's. The synthetic vertical table is scored with the real horizontal table.
Pass: the interval's lower bound is above .3 in at least 16 of 20.

(b) Real openers with middle lines shuffled within paragraphs (first, second and last fixed),
scored with the real horizontal table. Vertical expectation is the real one (it does not change
under the shuffle). Pass: the interval includes 0 in at least 18 of 20.

If either fails, the manuscript scores are withheld and the result is control-failed. The score
phase refuses to run until both control files exist and pass.

## Verdict (ZL3b, primary)

| Verdict | Rule |
|---|---|
| line-like | rho interval lower bound above .3, and at least 5 of the 7 pairs have horizontal O/E above 1 with raw p < .05 |
| unlike | rho interval includes 0, and at most 2 of the 7 have horizontal O/E above 1 with raw p < .05 |
| mixed | anything else |

IT2a is scored the same way and reported beside. It does not change the ZL3b verdict.

## Beside (exploratory)

The junction table against the vertical table, same statistic and interval, no verdict. Full
tables of vertical, horizontal and junction log O/E per pair.

## Fixture

`t702_rho.py fixture` runs T658's fixture, enumerates all orders of a five-word line for both
expectations, checks the observed pairs, short lines, ranks, Spearman on a known case, page
aggregation and shuffle bookkeeping. `--mutate=opener` (use word 1) and `--mutate=self` (drop
the same-class correction) must fail it. Both do.

## Run

`scripts/t702_run.sh`: eligible, then controls a and b in parallel, then score ZL3b and IT2a in
parallel, then report. Up to 4 processes at nice 10.

## Amendment (before any manuscript rho)

The first form of control (a) mixed the horizontal transition table with the marginal by a weight
lambda in 0 to 1. Lambda saturated at 1 and the synthetic opening MI stopped at 0.0595 nats
against the manuscript's 0.1098, so the control could not reach the target MI and passed 0 of 20
(rho .35 to .56, lower bounds .11 to .26). That run is kept as `controls_a_v1.json` and
`controls_a_v1.log`. The horizontal table alone is weaker than the vertical one. The amended
control sharpens the horizontal O/E by an exponent so the synthetic text reaches the target MI.
Control (b) is unchanged and passed 20 of 20. No manuscript rho, interval or verdict has been
computed.
