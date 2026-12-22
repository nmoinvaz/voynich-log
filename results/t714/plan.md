# T714 · The GC ending-link residual by glyph agreement

Exploratory follow-up to [T713](../t713/README.md). Freeze before measuring.
Keep its original three-reader agreement on token counts, section assignments,
T369 ratio R, shared ending categories, ten seeds, page-attached null shuffles
and 2,000 paired draws from the union of pages in each section. Reproduce the
full T709 and T713 tables byte for byte before new results. Verify a synthetic
word split, glyph change, unreadable token, line membership, final-glyph edit,
alignment tie, deletion and decision boundaries. Keep deliberate errors runnable.
Stop on a failed check or empty bootstrap sample.

## Primary split

On the lines where counts differ, rejoin only T713's GC split events. Group
membership uses the original ZL and GC glyph strings, concatenating atomic
EVA glyphs across all word boundaries including uncertain spaces. Keep all
lines. Group i requires identical fully readable sequences, as in T713.
Group ii is the complement. A glyph mismatch cannot be confirmed on unreadable
lines. Report them separately and repeat ii on readable mismatches alone as a
sensitivity check. Show inventory, contributing lines and pages.

Use the same page multiplicities in every group and both readings. Keep the
original section-level word division and recompute R within each group, including
its within-page shuffle reference. Report ZL, GC and GC−ZL and the latter
contrast in ii minus i using paired draws and 95% percentile intervals.
Do the same for agreeing counts with the readings untouched.

Only the original B comparison on lines where counts differ decides. Call
glyph-driven if ii's GC−ZL interval lies above zero and i's contains zero,
spacing-driven if i's lies above zero and ii's contains zero, mixed otherwise.
An endpoint at zero counts as inclusion. A, agreeing counts and the fully
readable sensitivity are descriptive.

## Final glyphs

For each fully readable mismatch, use the two unspaced sequences. Align by
minimum unit insertion, deletion or substitution cost. Check every ZL-final
glyph against all optimal paths via prefix and suffix costs. Count a different
reading only when all optimal paths put it against the same GC position,
that position is word-final too, and the glyph differs. Tabulate the ZL to
GC substitutions, unchanged endings, nonfinal partners, deletions and
ambiguous positions separately for both count classes and sections.
