# T687 · Word length across the inside of a line

Fixed before counting or scoring #289. No inside-word slope has previously been computed for
any of these texts in this project, per the registration. [T667](../t667/tables.md) reported
first and last contrasts for both the Voynich and the manuscript panel.

## Sample

Import T667 and its T663 readers. Use the same frozen 21 T652 manuscripts and six Voynich
readings by section, normalized letter or EVA glyph lengths, split-word conventions,
readability and page units. Verify the input hashes, inventory and ordered T667 records.
Take its continuing lines, which omit last lines. Exclude block or paragraph starts as
marked by T663, including pilcrows. Require a readable opener after removal of any incoming
fragment, as in T667's First sample. Require at least six retained words. Show the losses.

For each text hold fixed the population word-length SD across all words on these eligible lines,
including both ends. Discard the first and last retained words for the slope. For n inside words,
regress length in text SDs on x = i/(n−1) for i from 0 to n−1, with intercept. Average slopes
equally over lines. Report T663's 95% percentile interval over 2,000 whole-page draws with
replacement, seed 663. Also fit the subsets x ≤ 1/3 and x ≥ 2/3 separately with the same
coordinates and SD, so even four inside words provide two points per subset.

## Gates before measurement

Check paragraph roles, word count, exact slopes on linear data, direction, scale, thirds,
whole-page weighting and an exhaustive toy permutation. Keep deliberate mutations runnable.
On sorted within-line lengths, verify the exact slope variance by two formulas. The weights
sum to zero, so the uniform permutation mean is zero. With population variance V of the
inside lengths in SD units and Sxx the sum of squared deviations of x, the line variance is

    V n / ((n−1) Sxx) = 12 V / (n+1).

Sum these variances and divide by squared line count for the variance of the mean.
As in T667, initialize Random(663) per text and independently shuffle each sorted inside
list in each of 200 draws. Divide each mean slope by its exact null SD. Require absolute
pooled mean ≤ .05, pooled population variance in [.9, 1.1] and every text mean within
3.5 standard errors of zero. Show all texts.

For ZL3b-B and T667's B3, D3 and H1, use the first twenty shuffles. On each shuffled
line add −.2(x−.5) text SDs to the lengths, without rounding. Run the same slope and
whole-page interval code. Check the exact mean shift and require the upper page endpoint
strictly below zero on at least 18 trials per text. Stop before observed scores if any
gate fails. Show the control graph in that case.

## Decision

Decide separately in ZL A and B. A crowding gradient requires the upper endpoint strictly
below both zero and the lowest manuscript mean. Flat if the interval includes zero, otherwise
between. IT2a, GC2a and the two inside thirds are secondary. Graph the full comparison.
