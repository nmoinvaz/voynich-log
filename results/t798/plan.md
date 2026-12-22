# T798 · Word spans at shared drawing cuts

Exploratory [#401](https://github.com/nmoinvaz/voynich-log/issues/401), frozen at 684a1c5f.
No opening scores. Require identical complete T442 native glyph streams on the same
folio and numeric P locus. Keep numeric glyphs atomic, commas as boundaries,
unreadable slots and the first alternative. Match internal literal `<->` cuts by
glyph offset without imposing equal word numbers. Keep one observation per shared cut.

Before examining agreement, test a moved word boundary and a substituted glyph,
check stable and shifted word indices, exclude alternate drawing marks from controls,
and verify the exact set of 51 spacing-only moves in T793. Commit these controls first.

Compare left and right spans exactly. Report left, right, both and neither as
indicators. Each target uses every ordinary shared boundary on its line
whose two ZL neighbor lengths match in ordered bins 1, 2, 3, 4, 5+. Both readings
must have an ordinary boundary there. Exclude either drawing mark on either side
of the comparison at the candidate cut. Reuse is allowed. Average controls within
target, then average differences equally over matched targets. Unmatched targets
stay in the coverage and raw rates only.

Give the pooled comparison and split by equal versus unequal word index at the cut.
Use Random(798) and 2,000 page samples with replacement from the represented matched
pages in each set, sorted before sampling. Restart the seed per set. Carry paired target
and control rows together with all cuts on the page. Report linearly interpolated
percentiles at 2.5% and 97.5%. No interval for fewer than two matched pages.
No inference from a new threshold. Record the unmatched loci, cuts and bins.
