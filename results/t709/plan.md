# T709 · Word-count agreement and neighboring endings

Exploratory. [T646](../t646/exploratory.md) examined the ZL–GC split before #312.
Commit before new measurements. The comparison concerns transcription and spacing only.

## Samples

Use the T653 locus reader and alignment by page and line number for ZL3b, IT2a
and GC2a through T637's pooled conversion. Use A and B paragraph lines present
in all three readings. Require identical token counts for the agreeing group,
including unreadable slots. Put all remaining common lines in the differing
group. Compare these assignments with T646's readable counts. Reproduce T653's
published inventory. Keep both groups fixed for all readings.

Use T646's file wrapper and T369's within-page statistic on the readable words
it retains, including its treatment of drawing gaps. As in T646's split analysis,
learn one common division into initial and ending parts from all three full
readings per section. Hold it fixed. R divides the excess mutual information
between neighboring endings after near-copy removal by the within-word excess.
Use the unchanged T369 natural reference ranges in T646's saved ZL table.
Do not refit those ranges to selected lines.

## Controls and intervals

Before new estimates reproduce T646's two-reader split sizes and ten-seed R
values for both sections to printed precision. Verify the GC adapter and T653
alignment. Check synthetic agreement, split, merge and decision cases. Exercise
deliberate faults. Use T646's seeds 368–377 and report their mean of T369 ratios.

Within section and class use 2,000 draws of whole pages with replacement,
NumPy default_rng(709) restarted for each cell, same page multiplicities for
all three readings. Use 2.5% and 97.5% linearly interpolated percentiles.
Subtract ratios within draws for GC−ZL and IT−ZL. Resample each page with its
T369 within-page partner shuffles attached, including the same shuffles when
a page repeats. This conditions on the realized permutations. Recompute pooled
mutual information and each ratio in every draw from the resampled cell counts.
The margins cancel between observed and shuffled information. Check this
weighted calculation against the original T369 call at unit page weights for
every seed and on a toy example with a repeated page. Stop on any mismatch.

## Decision and descriptive boundaries

Only A decides. Spacing-dependent if both paired intervals contain zero on
agreeing lines and at least one excludes zero on differing lines. Reader-independent
if all four include zero. Otherwise mixed. Show B under the same measurements.

For each pair of readers on differing lines, require fully readable identical
atomic glyph sequences before comparing boundaries. Partition at shared word
boundaries. Count exact 1-to-2 splits and 2-to-1 mergers in that direction,
plus more complex differences. Report the final glyphs of both parts in the
two-word reading, separating the new internal boundary from the shared end.
Show the losses. Equal word counts need not imply identical boundaries.
