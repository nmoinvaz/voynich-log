# T624 · Do neighboring herbal spellings reverse their order of preference?

Fixed before running #35 part 4. F416's exploratory comparison in T386 removed both end glyphs.
Here a preference is a frequency ranking within a pair. A reversal means that A has more x than y
and B has more y than x, or vice versa. This is a spelling statistic. It cannot establish that x and y
mean the same thing.

## Sample and score

Use T386's paragraph loader, all herbal pages ($I=H), Currier A against B, separately in ZL3b-n
and IT2a-n. Strip the first and last glyph from each word. Require at least two remaining glyphs
and at least three occurrences of the core across A and B combined. This excludes tiny fragments
and one-offs even when closely related words would share them. Count each unordered pair separated
by one glyph insertion, deletion or substitution once. The statistic is the fraction of all such
pairs reversing preference. Ties count as no reversal. Report the tie count as well.

## Null and rule

Keep every core's exact A and B counts fixed. Randomly relabel the vertices of the one-edit graph
within groups of the same length and pooled frequency band (3, 4–7, 8–15, 16–31 and so on).
An entire vertex moves at once, preserving shared endpoints, the graph, and the paired counts.
Include isolated cores in this permutation. The null assumes comparable cores within each group
are exchangeable as neighbors. It does not condition on individual glyphs or subjects on the page.

Use 4,999 draws per transcription with seed 624. Compute both permutation tails including the observation.
Favor extra reversals if the upper tail is at most .01 in both transcriptions. Count a deficit against
the hypothesis if the lower tail is at most .01 in both. Otherwise call it undecided. These are two
readings of the same pages. Neither a deficit nor a null result rules out particular spelling changes.

## Checks before the manuscript

Use the same word trimming, graph construction and scoring on synthetic herbal lines with 100 disjoint
one-edit pairs, each core having counts (8,2) or (2,8). Start by shuffling the balanced counts over the
vertices. In positive copies set the first 70 pairs to opposite preferences and shuffle the remaining
balanced counts. Require all 100 expected edges, at least 70 reversals, and upper p ≤ .01 for at least
18 of 20 plants. Require at most two upper p ≤ .01 flags in 20 shuffled controls. Use 499 draws per
test with a random stream seeded 6240. Also check a small fixture with insertion, substitution, a tie,
a two-edit exclusion and an excluded short word. Stop before real scoring on any control failure.
