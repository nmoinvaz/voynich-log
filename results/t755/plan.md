# T755 · Older divisions at shared doubtful gaps

[Issue 358](https://github.com/nmoinvaz/voynich-log/issues/358).
Exploratory manuscript statistics. Freeze this plan before measuring
alignments, then commit alignment and power checks before estimating
observed odds.

## Alignment and gaps

Use T744's full ZL3b-n paragraph frame, including lines without any
doubtful marks. Require unique page and locus identifiers and exact
identity of the entire unspaced sequence of atomic EVA glyphs. Parse
each piece before concatenation. Reject the line for that reading if
it contains either drawing code, an unreadable or an unmapped token.
No skipping pieces, approximate matches or matches across loci.

Use T744 for ZL and GC2a. Read FG2a-n and CD2a-n separately through
T742. Convert every unit with T442b's frozen pooled table, including
T742's combined FG bench gallows. Both periods and commas count as
cuts. Verify T742 opener agreement and T744 alignment inventory.
Report by ZL section how often each older reading matches ZL, both
over all ZL loci and conditional on readable drawing-free paired loci.
Show triple matches and shared gap counts as well.

Require exact alignment of ZL and GC and the tested older reading.
Use only glyph offsets where both ZL and GC place a boundary. A GC
join supplies no mark status. Compare two commas with two periods.
An outcome is absence of a cut in the older reading at that exact
offset. Nearby extra cuts do not change this outcome. Beside the pooled
result show each exclusive single-reader comma group against both
periods. Also show both against neither for o before gallows alone.

## Statistic and gate

Stratify by page and T745 pair from the adjacent glyphs. Use every
pair. Report the number of strata and pages with variation in both
the mark group and the older division. Within each stratum let a,b
be older joins and cuts among exposed gaps and c,d the same among
references. The Mantel–Haenszel odds ratio divides the sum of ad/n
by the sum of bc/n over strata of size n. Check against T680.

Draw whole pages with replacement using Random(755) reset per interval.
Keep pages with any comparison gaps, in first-seen order, including
those with zero contribution. Use 2,000 choices draws and linear
2.5th and 97.5th percentiles. Keep positive over zero as infinity.
Report and omit undefined zero-over-zero draws.

For the pooled both versus neither comparison discard outcome positions.
Keep only n gaps, h exposed and m older joins per stratum. Derive the
exact null anew per copy from the margins at unit odds. Check its
expected overlap hm/n and balanced expected cross-products. Use the
T744 conditional distribution to plant odds of two. The probability
of k exposed joins is proportional to

    choose(h,k) choose(n-h,m-k) 2^k

Use Random(1755) continuously, 20 copies of FG then 20 of CD in
source order. Apply the same bootstrap to each. Count detections
when the lower endpoint is strictly above one. Require at least 16
in each reading. Check compound units, unmapped tokens, drawings,
alignment, shared offsets, exclusive groups, conditional probabilities,
odds, page multiplicity and thresholds on toys. Keep runnable faults.

## Decision

If either reading misses the gate call untestable. As in T744 still
report the observed comparisons as descriptive after freezing the
alignment and gate. Require byte-identical gate and alignment on replay.
If both pass, call old ambiguity when both pooled intervals are strictly
above one, not when both intervals include one, and mixed otherwise.
The word "not" is the issue's decision label. It does not establish
that a space was clear or that the readings are independent.
