# T707 · The seven opening pairs by paragraph position

Register before counting [#310](https://github.com/nmoinvaz/voynich-log/issues/310).
Use ZL3b-n to decide. Show IT2a-n and GC2a-n separately. They read the
same manuscript. The seven pairs were selected on these data, and T705
has already reported the first position on pages with paragraph breaks.

## Sample and disjoint positions

Use T658's loader and twelve opening classes. Recover page, Currier
language and section ($I) from the same T644 paragraph build. Render GC
through the T442 map. Count y→o, y→d, o→q, d→q, s→q, q→ch and q→sh.
Each neighboring pair within a paragraph goes to its first matching row.

| Position | Rule |
|---|---|
| 1→2 | Every paragraph with at least two lines |
| 2→3 | Every paragraph with at least three lines |
| Last | Penultimate above final, if at least four lines |
| Middle | Remaining edges from 3→4 through the edge ending on the penultimate line |

Thus a two-line paragraph contributes only 1→2. A three-line paragraph
adds only 2→3. A one-line paragraph contributes nothing. Pool the middle
as one position. No adjacency crosses a page or paragraph.

## Control stage

Keep upper slots fixed. Break the pairing by working on separate sorted
inventories for each position × language × section. Exchange lower
openers uniformly within each of those pools. As in [T705](https://github.com/nmoinvaz/voynich-log/issues/308),
the exact expected count for x→y is the sum of upper x count times lower y
count divided by pool size. Check the total against 10,000 exchanges with
Random(707) reset per reading and position. Require agreement within four
Monte Carlo standard errors or exact equality if constant. Retain A and B
totals beside the pooled totals. An exchange randomizes lower slots, so a
middle line can also be an upper slot. This is a test of paired inventories,
not a generator of coherent whole paragraphs.

Use the inclusive upper p = (1 + number of null totals ≥ count)/10,001.
The cut is the smallest integer with p < .05. With the same random stream
after the null, make twenty further exchanged bases for each pooled position
per reading. Report unplanted hits. Swap lower openers only within pools to
reach round(1.37 × exact pooled expectation), nearest integer with ties to
even. Use only swaps moving toward the target without passing it. Check
inventories, margins and totals. An unattained target is a miss. A position
is testable with at least 16 detections in 20. Print target minus cut. A
fixed total tests attainable significance. It does not estimate power over
fluctuating effect sizes. A and B separately are descriptive.

Before the gate, test the role boundaries and T658 class fixture, enumerate
a short null exactly, test swaps and check a tied p cutoff. Commit the gate
before any observed counts. Verify the frozen file on the scoring path.
After the gate, sum all four positions against the stored T658 totals for
each pair and reading. Check T705's cross-break counts and ratios and the
first position on its restricted pages, then show these separately.

## Intervals and decision

For each reading and scope draw 2,000 whole-page samples with replacement
from all its paragraph pages using Random(1707). Reuse the page draws across
positions and recompute the observed count and exact expectation in each
draw using page multiplicity. Report 95% percentile intervals for total O/E
and show individual pair O/E per position. Treat zero denominators as
undefined and report any lost draws.

Require a testable middle for either conclusion. Call front-loaded when
1→2 is also testable and its lower limit exceeds the middle upper limit.
Call even when every testable interval overlaps the middle interval,
including a shared endpoint. Otherwise call mixed. Report a failed middle
gate as untestable. Overlap is the issue's decision rule and does not
establish equality. Only the pooled ZL positions decide.
