# T652 · Power before opening shares

Apply [T641](../t641/plan.md) with the changes in #261. No observed prose opening shares
until the candidate list, source versions, filters, line counts and power decisions have
been committed. This plan fixes the analysis before the power check. The candidate table
will close recruitment before the observed run. Keep all qualifying witnesses.

Start with all twelve T641 witnesses, retaining their original vocabularies and controls.
Seek additional pre-1550 prose manuscripts in the e-NDP Paris registers, the Vienna HTR
schools, Berlin Faithful Transcriptions and the Herne collection. Prefer sources marking
line-end splits. Inspect further collections if needed to reach the minimum. Screen for
manuscript identity, date, prose and unambiguous public domain, CC0 or CC BY status before
admitting a candidate to the power check. Record source-level exclusions separately.
No pooled volumes except the Lisbon pair already treated as one by T641. No verse arm.

Keep physical lines in reading order within each main text block. Set aside first lines
of pages or blocks and initial pilcrows as in T641. Use original segmentation and marks
where available. Explicit line-end continuation marks take precedence. Use T641's split
filter for potential unmarked continuations and record exclusions per witness. Pool
interior vocabulary within each language and new collection separately. Fold capitals
and discard combining marks as in T641. Exclude lines without alphabetic tokens.
Record dataset-specific region and markup rules with the source inventory.

## Checks

Reproduce T632's published tables and T641's controls. Check artificial splits and a
synthetic known preference through the T641 path. Exercise deliberate mutations.
For selection, strip observed order by sorting initials within each later line before
the power check. Use T641's exact moments and trial rules. Only initials on at least
100 words count. Choose distinct letters from the multisets for which the first integer
at or below 0.4 times expectation and the first integer at or above 2.4 times expectation
are feasible and each reaches five standard deviations. Prefer the largest expectation
for the low letter, then for the high letter. Seed Random(641) for each witness.

On twenty within-line shuffles flag at most one false positive. Plant both habits as
in T641 and recover both in at least eighteen trials. A witness without a feasible pair
fails power. Report every screened candidate, including all short witnesses. Require
at least 1,000 later lines after filtering and passing controls. Stop without observed
measurements unless at least twelve qualify, including at least four Latin manuscripts.

## Decision

Only after committing the selection, restore the original order. Report T632 counts,
exact within-line expectations, ratios and z by letter for later lines and separately
for first lines. A manuscript qualifies as Voynich-sized if a letter reaches at least
2.4 times expectation and another at most 0.4 times expectation, both with absolute z
at least five, on later lines. Call the result ordinary if at least a quarter qualify,
unusual if none does, otherwise mixed. Also report T586 same-initial adjacent-line O/E
within blocks against the exact random-order expectation, outside the decision.
