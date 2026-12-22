# T735 · Are doubtful spaces concentrated on particular lines?

[Issue 338](https://github.com/nmoinvaz/voynich-log/issues/338). Exploratory.
Commit before counting. Use all ZL paragraph loci as the frame, with
separate ZL3b-n and converted GC2a readings. Match page and line number.
Use ZL page metadata for sections A and B and hands 1, 2 and 3, including
the original H on f85r2. Pool all sections and hands for decisions.

## Gaps and lines

A comma is internal to a T711 group, so counting only separators between
groups would omit every doubtful space. As agreed before scoring, keep
original period and comma gaps between consecutive pieces whenever both
pieces belong to fully readable groups. Count every internal comma in a
chain. Never bridge an unreadable group or count a drawing break. Include
a line for that reading if it has at least one eligible gap. A marked
line has at least one eligible comma. Use T711 and T727 helpers. Check
T680's original comma counts before exclusions. Record missing lines and
lines lacking eligible gaps.

## Clustering

For each page keep gap counts by line and the total number of marks.
For each reading restart Random(735). In source page order sample the
marked gap slots uniformly without replacement 10,000 times per page.
This is equivalent to exchanging flags among that page's gaps. Record the
number of lines with at least two marks in each draw. Divide the observed
total by the sum of the page null means. Also calculate the exact expectation
from the probability of zero or one success under a hypergeometric draw.
Give the simulated mean, exact mean, null SD and inclusive upper tail with
one added to both counts. Use the same page simulations for the subsets.

## Position and agreement

Assign paragraph positions before exclusions in each original reading.
Start at a page change, an explicit start or after a paragraph end. A
single-line paragraph is both first and final. Middle excludes both.
Use ZL drawing gaps in both readings. For each flag compare marked odds
inside versus outside it, stratified by page. Give shares on flagged,
other and all lines. For agreement use the intersection of eligible
loci, with no restriction on word count. Compare GC marking odds on
ZL-marked versus other lines, by page, and show joint hits against the
sum of page expectations. Use the Mantel–Haenszel ratio of summed ad/n
to summed bc/n over page tables.

## Intervals and decision

Per comparison restart Random(735). Draw 2,000 samples of whole contributing
pages with replacement via choices, in first-seen order. Retain multiplicity
and recompute the pooled ratio from page sums. Use linearly interpolated
2.5th and 97.5th percentiles. Retain positive over zero as infinity, omit
and count zero-over-zero draws. Check analytical expectation by enumeration,
page weighting, comma chains, unreadability, drawings, singletons, known
association and the decision boundaries on toys. Verify real MH values
against T680 and check that simulated means agree with exact ones within
six Monte Carlo standard errors or roundoff. Stop on failed checks and
keep deliberate faults runnable. Commit toy checks before scoring.

Call line-level only if both pooled clustering intervals and the pooled
agreement odds interval are strictly above one. Call single gaps if both
pooled clustering intervals include one. Otherwise mixed. Position, hands
and sections are descriptive. Page adjustment does not equalize line
length in the agreement comparison. Reader uncertainty cannot identify
a writing condition by itself.
