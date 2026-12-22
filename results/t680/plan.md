# T680 · Uncertain spaces at the right margin

Fix before scoring. Follow [#283 and its final clarification](https://github.com/nmoinvaz/voynich-log/issues/283).
Measure the transcription's own separator flags. The marks alone cannot
establish a physical distance or deliberate compression.

## Reproduction first

Use T418d2's original ZL3b-n pgaps. Compare k1 to mid, leaving out k2.
Count every stratum by page, left final glyph, right first glyph and
right word length bin. Require the new Mantel–Haenszel calculation
within .05 of 2.24 and the original 19,465 gap records including k2.
Show the unstratified odds ratio on the same comparison. Stop here
on failure before loading GC2a.

## New comparison

Use T667's filtered A and B lines, including its readability, vocabulary,
paragraph boundaries, split rules and four readable words minimum.
Check line totals against T667. Use T442's original token separators
including GC2a commas, with T637's GC conversion for glyphs and T667
eligibility only. Check mark totals against T442a's paragraph inventory.
Report all loci separately to check the issue's count. Ignore drawing
breaks and any gap adjacent to an unreadable or removed word. Never
bridge a missing word or shift a target inward. Include every other
readable adjacent gap, even on a line whose target is unavailable.

Use the physical gap immediately before the final word against every
other gap. Define three strata by the glyph to the left, o, any of
y n r l m s g, and all others. Sum a*d/n over strata and divide by
the sum of b*c/n, where a and b count uncertain and plain target
gaps and c and d the corresponding other gaps. Show counts and rates.
Pool continuing lines for the decision. Also show the gap one word
earlier against all others, each language separately, paragraph-final
lines and ZL. Report the same diagnostics for both positions.

## Controls before observed scoring

Shuffle marks independently within each line and left class. There
is at most one target in a line. With m marks in n gaps of its class
its shuffled indicator is a uniform integer below n testing less than
m. This exactly marginalizes all other placements since the remaining
marked count is fixed given that indicator. Check on enumerated examples
and test deliberate errors in the odds, gap and exchange calculations.

Use 10,000 draws with Random(680) reset for each comparison. Report
inclusive upper-tail p with one added to both counts. With Random(1680)
generate 20 more independent GC2a continuing-line shuffles. Require
at most one p below .01. For each shuffled sample move marks between
the target and other gaps within the same line and class. Visit
eligible swaps in random order toward an odds ratio of 2.0. At the
first crossing take the nearer side, breaking ties in favor of fewer
swaps. Require 2.0 to be bracketed and the planted result to meet
the replication rule in at least 18 trials. Report achieved odds and
swaps. The plant tests discrimination at a fixed effect size.

If controls pass, GC2a replicates at odds ratio ≥ 1.5 and p < .01.
Use the issue's no-crowding label at odds ratio < 1.2 or p > .05.
Otherwise undecided. Only pooled GC2a continuing last gaps decide.
On control failure stop before scoring observed GC2a.
