# T740 plan: do paragraph-final lines get fewer doubtful marks per usable gap?

[Issue 343](https://github.com/nmoinvaz/voynich-log/issues/343). Exploratory, manuscript statistics. Committed before any observed ratio. Code: `scripts/t740_final.py`, runner `scripts/t740_run.sh`.

## Data

T735's `read` unchanged: ZL3b-n primary, GC2a-n beside, the same pages, lines, eligible gaps (`Line.n`), marks (`Line.marked`) and paragraph positions. A line's role is final if flagged Final and not First, first if First and not Final, middle if Middle. Single-line paragraphs (both flags) belong to no role, but their gaps stay in the page's pool. Drawing lines stay too, as in T735.

## Statistic

For each page, M marks sit among N usable gaps, of which Nf are on final lines. Under exchange each mark lands in a uniform gap, so the expected marks on final lines are M Nf / N (hypergeometric mean). The ratio is the sum of observed final-line marks over the sum of these expectations, pooled over pages. The ratio is also checked by 10,000 exchanges per page (`Random(740)`, `sample` of M slots among N, restarted for each reading): the simulated pooled mean must match the exact mean within six Monte Carlo standard errors. The page-bootstrap interval resamples whole pages 2,000 times (`Random(740)`), takes the ratio of sums and uses the 2.5th and 97.5th percentiles; zero-over-zero draws are dropped and counted.

## Gate (committed first)

Per reading, 20 copies: place each page's observed number of marks uniformly among its usable gaps, then keep each mark on a final line with probability .8 (thinning). Recompute the page expectations from the thinned page totals and the interval as above. A copy is detected when its interval's upper end is below 1. The reading is testable when at least 16 of 20 copies are detected; the whole task is untestable if either reading is not. As a control, 20 unthinned copies per reading show how often the same test fires without thinning. The gate uses each page's mark total and gap counts, and no observed final-line count. If untestable, the score phase stops and computes no observed ratio.

## Decision (pooled, all pages, final lines)

- Room effect: both readings' intervals lie below 1.
- Gap count only: both include 1.
- Otherwise: mixed.

## Beside (descriptive, no decision)

The same ratio for first lines, middle lines, Currier A and B pages (T735's `subset`), and final lines split by word count against the page's median line (below the median, or at or above it; the median is over the page's lines that have a usable gap, counting all words in the line's reading).

## Checks

`fixture` covers roles, the expectation by enumeration over all subsets, page weighting, the decision boundaries (an interval ending at 1 is not below 1) and the gate (thinned synthetic pages are detected at least 16 of 20, unthinned at most 3 of 20). Three mutations (`expect`, `edge`, `nothin`) each fail it. The exchange mean check stops the run on failure.

## Outputs

`gate_ZL.json`, `gate_GC.json`, `score_*.json`, `tables.md`, `README.md`, `t740.svg` (one SVG).
