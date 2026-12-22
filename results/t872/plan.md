# T872 · First-word o in labels and comparable running lines

Issue #475 follows T863. Does the preference persist against P lines on the same page, after matching
both total word count n and the number k of words beginning with o? Test each reading separately.
Use the T409 locator and cleaning for L and P. Before tag deletion turn both <-> and <~> into dots.
Commas split words. As in T863 require unique page and numeric locus keys per kind, two or more
nonempty pieces and every piece readable a-z with at least two T409 glyphs. Drop an entire bad locus.

Require 0 < k < n. Match all eligible L and P loci by page, n and k. Report losses from requiring a
same-page P of equal n before requiring equal k. Within each matched stratum fix the L and P counts
and the pooled number beginning with o. Uniformly exchange L status within stratum. Use the sum X of
o-first labels with the exact inclusive upper tail from independent hypergeometric distributions.
Report both shares and expected X, and repeat without comma loci as descriptive. A full sample gives
a positive result at p <= .05. Two positives mean supported, neither refuted at the gated strength,
a split undecided. No inference about meaning.

## Gate before any new contrast

Reproduce T863's inventories and its two X values under the original boundary rule first. Test both
gap signs, a bad first piece, constant strata, exhaustive two-stratum agreement and a deliberate error.
Stop on a fixture failure. Save only matched margins and coverage. Use Random(872), ZL then IT,
drawing X from integer convolution weights. Multiply each weight by 4^X in the planted arm.

| Arm | Trials per file | Required calls |
|---|---:|---:|
| Uniform | 200 | <=16 |
| Fourfold tilt | 200 | >=160 |

If either gate fails, report untestable and stop without measuring the matched contrast. Commit the
gate before scoring.
