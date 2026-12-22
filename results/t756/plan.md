# T756 · Pool glyph pairs across pages in a section

[Issue 359](https://github.com/nmoinvaz/voynich-log/issues/359).
Exploratory because [T755](../t755/README.md) already reported the
counts. Freeze before estimating section-stratified odds. Reuse
the T755 alignment and gap groups. Keep all pages with comparison gaps,
including those supplying only one group.

## Two families

* Older readings decide. Compare older joins at two modern commas
  against two periods, for FG2a then CD2a. Use section by T745 glyph
  pair. Section means ZL A, B or Other as in T755. Check the T755
  alignment and original margin counts.
* Separately rerun [T753 Length](../t753/plan.md) using each reading’s
  own off-page dictionary. Compare doubtful marks at common versus
  unseen joins in ZL then GC. Retain both bins for joined length and
  shorter-piece length in the section by pair strata. Check the T753
  margins.

Only the pooled rows. Pooling can increase the number of comparable
gaps while leaving differences between pages uncontrolled.

## Bootstrap and gate

Compute the Mantel–Haenszel odds ratio from pooled stratum tables.
Draw whole pages with replacement in first-seen order 2,000 times with
Random(756) restarted per reading. Apply the same page multiplicities
to every group. Rebuild all stratum cross-products and denominators
within every draw. Use linear percentile endpoints at 2.5% and 97.5%.
Keep infinite positive ratios. Drop and count zero over zero.

Before observed odds discard all outcome locations. Keep exposed and
reference slots on their original pages. Preserve total outcomes within
each section stratum. Draw exposed outcomes k using T755’s conditional
law with odds 2 for the older readings and T753’s 1.5 for length.
Allocate k within exposed slots and the remainder within reference
slots by simple random sampling without replacement in page order.
Use Random(1756) restarted per family, continuous across its readers,
20 copies per reader. Recompute the exact unit-odds null for every
copy. Require the lower page endpoint above one on at least 16 copies
for each reader. Check the pooled margins, allocations, MH cross-products,
zero cells and bootstrap multiplicities on toys. Commit the gate
before any observed stratified odds. Require an identical replay.

## Decision

If either older reading fails, call untestable and label both observed
estimates descriptive. Otherwise call old ambiguity if both intervals
lie above one, “not” if both include one, and mixed otherwise.
This concerns older divisions on aligned lines. It cannot measure
physical spacing. Report the Length comparison only if its own two
gates pass. It has no bearing on the primary decision.
