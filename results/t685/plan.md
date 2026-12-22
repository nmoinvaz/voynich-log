# T685 · Later-line opening shares by hand

Fix before scoring any observed hand. Follow [#287](https://github.com/nmoinvaz/voynich-log/issues/287).
ZL3b-n decides per glyph. IT2a-n is descriptive and covers the same pages.
The pooled ZL effect used to define the sensitivity check was already
reported in [T632](../t632/t632.md).

## Inventory and statistic

Use T632's reader, first readable word and later paragraph lines unchanged.
Include paragraph ends except single-line paragraphs. Pool A and B within
each hand. Use T668's paragraph loader and ZL page hand header for both
readings. Check page order, later-line counts and inventories against
the input loaders and earlier reports. Omit pages lacking a hand from
hand tests. Show losses and hands with no later lines. Use the ZL header
for f85r2 as filed. Do not inherit T668's 50-line floor.

For each of y, t and ch, divide its count of openings by its total
number of word occurrences as first glyph on these lines. For a line
with k of n words starting with the glyph, T632 gives p = k/n and
variance p(1−p) for the opening indicator under within-line shuffling.
Sum over independent lines and check exact moments against integer
convolution of the two outcomes per line. Use exact inclusive
Poisson-binomial tails in the registered direction, upper for y and t,
lower for ch. With no words or zero variance a cell cannot pass.

## Power before any observed hand shares

Take the published ZL later-line opening count summed over A and B.
Subtract T632's exact pooled expectation from all those lines and divide
by twice the pooled number of words beginning with that glyph. This
signed change in share applies to every hand in both readings. Multiply
by that cell's number of words beginning with the glyph. Round the
magnitude to the nearest integer, halves up, retaining direction.

For each reading, hand and initial restart Random(685). For each of
20 trials exchange the opening word with a uniformly chosen position
in each line, including itself. Start from sorted inventories so the
gate never uses the observed position. Shift that shuffled count by
the fixed rounded change. Sample eligible lines without replacement
and exchange their opening word with a uniformly chosen word of the
required type on that line. Preserve all inventories. An impossible
shift is a miss. Report the unplanted and planted counts and tails.
At least 16 detections at p < .01 are required for that cell.
Check known small examples by exhaustive position combinations and
exercise mutations for grouping, moments, planted shifts and decisions.
Commit the gate and controls before scoring.

## Decision

Show observed shares, expected shares and deviations in null SDs after
the gate. Report untestable cells separately from evidence for or against
sharing. Use T668's decision rule independently for each glyph over its
testable hands. Fewer than two gives untestable. Shared requires every
testable hand in the predicted direction with p < .01. One hand's
requires exactly one such hand and p > .05 in all other testable hands.
Otherwise mixed. These comparisons cannot isolate a hand from language
or section, or establish what produced the line-start pattern.
