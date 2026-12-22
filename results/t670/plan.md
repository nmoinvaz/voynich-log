# T670 · Match continuing lines to the last line of their paragraph

Exploratory regardless of outcome. [F451](../t418c2/t418c2.md) and
[T667](../t667/README.md) already showed the direction in Currier B.
Register before any matched contrast. Use [#279](https://github.com/nmoinvaz/voynich-log/issues/279)
with the coordinator's clarification of the filters and controls.

## Units and contrasts

Import T667's readers and statistic. Use Currier B in ZL3b-n, GC2a
and IT2a-n. Use each reading's own paragraphs. Retain T667's original
physical paragraph boundaries even when the terminal line is excluded.
Require a readable final token and at least four readable words.
Use T667's split filter unchanged in one sample. In the other, retain
the opening token and every readable end, including before an unknown
opener. Drop unreadable words when counting length and matching.
For each reading and filter hold the population SD of word lengths
on all its eligible continuing lines fixed.

D is the last word's length minus the mean of all other lengths on
the line, divided by that SD. Match every eligible paragraph end
to all eligible continuing lines in its paragraph with the same word
count. Only if there are none, take all within one word. Count all
losses. Average the continuing Ds within paragraph and subtract its
final D. Average these differences equally over matched paragraphs.
The unmatched comparison subtracts the mean of all eligible final Ds
from the mean of all eligible continuing Ds, weighting lines equally
within each group.

Use 2,000 whole-page bootstrap draws with replacement, Random(670)
reset per comparison on pages represented in that comparison, in
source order. Keep multiplicities and recompute the means. Redraw
an empty denominator. Use linear 2.5% and 97.5% percentiles.

## Controls before any observed contrast

Verify the filtered inventory and scales against T667. Test exact
matching priority, ties, exclusions, page weighting and known variance
on fixtures, with deliberate failures. Shuffle sorted lengths within
each matched line independently, Random(670) reset in each cell.
For n words and scale s, a line's variance is

    (n sum(x²) − sum(x)²) / ((n−1)² s²).

The exact expected contrast is zero by symmetry. Add the final variance
and the sum of continuing variances divided by squared match count per
paragraph. Sum over paragraphs and divide by squared paragraph count.
Check against direct enumeration over the possible last positions.

Apply T667's checks across the six cells. Divide each of 200 shuffled
means per cell by its exact SD. Require absolute pooled mean ≤ .05,
population variance in [.9, 1.1] and each cell's absolute standardized
mean times √200 ≤ 3.5. Show both means and standard errors in units of
one standardized shuffle.

On each of the first 20 shuffles subtract .3 from the continuing D
of every matched continuing line. On the same shuffled base separately
subtract .3 from every matched final D. This models .3 SD shortening
with scale and matches fixed. Require the page interval wholly below
zero for the first direction and wholly above zero for the second in
at least 18/20 trials each in every cell. Show all cells and stop before
any observed contrasts on failure. Report power limits at the fixed size.

## Decision if all pass

Break-specific if matched intervals exclude zero in ZL and GC under
both filters. Report directions. Explained by composition by rule if
unmatched intervals exclude zero and matched intervals include zero
in both readings under both filters. Otherwise undecided. IT2a beside.
Matching cannot establish deliberate shortening or equal physical space.
