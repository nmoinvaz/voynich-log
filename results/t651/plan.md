# T651 · q above ch in the third transcription (#260)

Before any GC count, fix the comparison and controls. Import T637's GC
conversion and token checks, T643's loader, exact distributions and plants,
and T644's encoding, conditional orientation and distance measures unchanged.
Use GC2a-n with T442's pooled table. Use ZL3b-n and IT2a-n directly in EVA.
Keep each reading's own paragraph marks. Pool A and B within each reading.
An opening is the first glyph of the first readable word, as in T637.

## Controls

Require the shared reader to return ZL's 63 forward and 23 reverse pairs
and the three differences 40, −1, 3. Check the exact counts and conditional
orientation against the existing synthetic fixtures. Compare GC's native and
rendered tokens through T637. Check agreement filtering on a toy paragraph
with a missing line and a changed initial. Retain deliberate errors.

With Random(651) make 20 fresh GC middle-line shuffles and a paired planted
text from each. Keep first, second and last lines fixed. As in T644 use
T643's observed ZL size, F = 63. Draw uniformly conditional on that total
with T643's exact sampler. A missing target is a failed control. Require
at least 18/20 planted replications and at most 1/20 unmodified replications
under the full rule below. Stop before observed GC or restricted ZL scores
and return nonzero on a control failure.

## Decision and comparisons

Count within-paragraph forward pairs F, reverse pairs and their difference
D at distances one, two and three. Use exact inclusive upper tails for F
under T643's shuffle and for F given each paragraph's observed number of
neighbors in either orientation under T644. Use D divided by all eligible
pairs at that distance. Replicate if both p values are below .01 and the
adjacent rate exceeds both longer rates. Fail if p for F exceeds .05,
otherwise partial. Only GC's q above ch result decides.

Show full ZL beside GC. Also take intact ZL paragraphs for which every
retained line has the same q, ch or other opening class in all three
readings. Join on page and numeric paragraph-text locus as in T442a.
Never align on surviving line index. A missing or unreadable whole line
drops its ZL paragraph, as does any class disagreement. Give missing
lines priority when tallying exclusion reasons. Paragraph boundaries may
differ across readings. Reconcile keyed openings against the original
readers before filtering. Keep this same subset for the descriptive
o above q and d above q rows. Also show these pairs for both full readings.

T586 selected the pair on ZL. GC reads the same pages, T442 learned the
conversion from ZL and IT2a, and a lost first word can promote a later
word. Report how many GC forward pairs involve such a promotion.
