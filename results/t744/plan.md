# T744 · Do readers doubt the same gap within a line?

[Issue 347](https://github.com/nmoinvaz/voynich-log/issues/347).
Exploratory. Freeze before any overlap. Only the pooled sample decides.
Repeat for A and B by ZL page metadata and, as a sensitivity check,
for lines with identical complete boundary sets.

## Aligned gaps

Use T727 paragraph loci in both readings, each token fully readable
and no drawing breaks. Require the same unspaced sequence of atomic
EVA glyphs. Parse before concatenation. Align original periods and
commas at the same glyph offsets. Keep only common gaps. Each reader
must mark at least one common gap on the line. Count every comma in a
chain, as in T711 and T735. Keep lines whose marks are forced by their
margins since the null includes those constraints.

## Gate before real overlap

For n shared gaps with z ZL and g GC marks, independently exchange the
two sets of flags within a line. The number marked by both is
hypergeometric. Its mass at k is proportional to
`choose(z,k) choose(n-z,g-k)`. Use the exact expectation z g / n
summed over lines as the denominator, also checking the sum against
10,000 independent uniform placements per reader per line with
Random(744) in source order. Check the simulated total mean to within
six exact Monte Carlo standard errors or roundoff. Report the upper
tail including ties and adding one to both counts.

Start from the margins alone. Multiply the mass at each k by exp(b k)
and normalize per line. Choose b ≥ 0 by bisection to give expected total
overlap 1.30 times the exact null total. Stop as untestable if impossible.
Sample 20 independent copies from those tilted distributions with
Random(1744), preserving all line counts. This samples the sufficient
overlap counts directly after discarding original positions. Verify
the laws by exhaustive enumeration on toys. Require the ratio's lower
page endpoint strictly above one in at least 16 copies. Commit gate
output before any real overlap. Recheck it byte for byte during scoring.

## Estimates and decisions

Report overlap as the fraction of common GC marks also marked in ZL,
its expected share, and observed divided by expected. Resample whole
pages with replacement via choices in first-seen order, Random(744)
restarted per interval. Sum hits and expectations with page multiplicity
on 2,000 draws. Give linear 2.5th and 97.5th percentiles. If the gate
fails, the call is untestable and all estimates are descriptive. Otherwise
call same gap for a ratio interval strictly above one, line only for
one inside the interval, mixed otherwise.

## Third reading

Require IT2a fully readable with no drawing gap and the same glyph
sequence. For each shared boundary the direct disagreement is a join
in IT. Also report a changed local division, defined as that join or
an IT cut inside either flanking span between common cuts where the
reader being compared has no cut. For the both-marked comparison
an extra IT cut must be absent in both. Include line ends as the outer
limits of the first and last spans. No claims about unalignable lines.

Compare ZL-marked (including both), GC-marked (including both) and
both-marked gaps separately against gaps neither reader marks. Require
both exposed and reference gaps on each contributing line. Pool counts
by page for Mantel–Haenszel odds ratios. Give page intervals as above,
keeping infinite positive ratios and reporting undefined draws. Report
line and gap counts for each contrast. These comparisons are descriptive.

Test atomic offsets, drawing gaps, unreadability, late extra cuts, exact
exchange, plant calibration, page multiplicity and threshold endpoints
on toys before scoring. Require prior separator inventories, T711
grouping and independently counted overlaps to agree. Keep deliberate
errors runnable.

## Source audit requested after scoring

Keep the descriptive sample fixed. Search the archive's unmodified
`voyn_101.txt` for each selected GC2a locus as a contiguous sequence
of native symbols. Expand IVTFF high codes to the original single bytes.
Ignore gaps in both strings during matching. Allow a substring of a
source line because the conversion split and renumbered loci. Search
the entire file, even across page names, and require a unique match.
Report duplicates and failures separately. Check the original comma
at each shared mark's native offset. Audit every GC gap on matched
lines alongside. Report any discrepancies by locus. This only tests
whether the marks predate IVTFF conversion.
