# T631 · Is y a line-start form?

Fixed before scoring #240. Read ZL3b-n and IT2a-n separately, pooling A and B within each
reading as in T375. Use T375 unchanged for lines, tokens, position shuffles and centered
excess. First reproduce the full end-side m z in each corrected T375 table to one decimal
(36.2 and 33.9, Random(375), 500 draws). F391 corrected F383 and F388 cautions that simply
finding another spelling mid-line need not identify a partner.

For start-side tests drop each page's first retained line and all marked paragraph starts
before collecting any tokens, including the reference. This follows T611's split. Use
T375's definition of in-line for starts (preceded by an ordinary space, including the
last word). Exclude words shorter than two glyphs. Keep after-gap tokens in T375's shuffle
pool but exclude them from pairing. Use Random(631) for each 500-draw excess test.

## Pairing and decision

For every first glyph g except y, tag a y-token as a hit if g with the identical remainder
appears at least once in-line. Include hits for multiple g. Within each remainder length
seen among both opening and in-line y-tokens, compare their hit shares. Weight both groups
by the counts of opening y-tokens in those strata. Report matched and unmatched counts.

For a one-sided test condition on each length's number of openings and total hits among
y-tokens. Compute the exact upper tail of the sum of opening hits by convolution of
hypergeometric distributions. This tests the length-matched gap because its observed
weighted in-line comparator changes with the same labels. Report raw and Bonferroni p
over **all** candidate glyphs within each reading. Require a positive gap and corrected
p < .01, y z ≥ 5 and g z ≤ −5, all in both readings for the same g. List every such
candidate or report no form found. The readings are of the same manuscript.

## Plant and stop

Before the real start test, shuffle positions within remainder using T375 shuffled with
Random(6310) to remove the original position effect. With Random(6311), change ch to y
independently at 30% of resulting later-line openings beginning with ch. Apply the same
excess and pairing rules as for the manuscript. Require ch to pass in each reading and
the end-side controls above to pass. Stop without scoring starts on any failure.
Check the stop with the plant removed. Also compare the pairing calculation with an
enumerated example. A match describes spellings and positions only.
