# T681 · Word division at the last gap

Freeze the rule before counting. Append the line inventory and commit it before any positional
disagreement count. Only the ZL3b-n base against GC2a-n decides #284.

## Sample

Use the ZL continuing paragraph lines of T667 (T663 reader), including its split checks, readability
and four-word minimum. Check the ordered retained records and both published section totals.
Pair paragraph lines by page and number. Use T637's pooled GC conversion, T442a's native separators
and T659's readable words. Require a fully readable line on both sides with identical sequences of
EVA glyphs, parsing compounds inside each word before concatenation. Match the full physical line,
including any suspected incoming fragment. Use separate matched sets against GC2a and IT2a.

A base gap is a native period or comma before a word. Exclude drawing breaks on either side at
that offset. A period or comma at that glyph offset in the other reading agrees. No boundary there
disagrees. Target the gap before the physical last word. If ineligible, omit that line from the
contrast without promoting another position. Compare to every other eligible gap on those lines.
For the earlier target use the gap before the penultimate word with the last gap among the references.
Plain-only excludes base commas. Reverse direction retains the same matched lines but uses GC's
word positions. Report these three variants, ZL A and B apart, and ZL against IT2a as secondary.

## Test

Stratify on the glyph immediately before the base gap, in classes o, closer (y n r l m s g), other.
For each class let a,b count disagreement and agreement at targets, c,d the corresponding counts
elsewhere, n their sum. Report the Mantel-Haenszel OR, sum(ad/n) divided by sum(bc/n).
An empty denominator with positive numerator gives infinity. A doubly zero ratio is uninformative.

Shuffle flags within each line and class. Only one target per line can change the statistic.
Draw its flag by testing a uniform integer below the class size against the class disagreement count.
Skip deterministic pools. Keep class margins fixed. Use Random(681) in section and file order
for 10,000 draws per comparison. Count ties in the upper tail and add one to both counts for p.
Crowding requires OR ≥ 1.5 and p < .01. None if OR < 1.2 or p > .05. Otherwise undecided.

## Gates before observed scores

Check a toy alignment, known stratified odds and exchange margins, then require zero disagreement
against self in all three readings. Calibrate on the primary comparison's line and class margins.
Use its fixed null draws for controls and observations. With a separate Random(68101), take twenty
independent exchanges. For each, also move flags from elsewhere in the same line and class to
unmarked targets, in random eligible order until OR first reaches 2. A failure to reach counts
as a miss. Require at least 18 planted crowding calls and at most one unplanted p < .01.
Keep deliberate errors runnable and stop before observed scoring on any failed check.

## Frozen line inventory

| ZL section | T667 lines | Other | Paired | Fully readable | Same glyphs |
|---|---:|---|---:|---:|---:|
| A | 829 | GC2a | 829 | 642 | 470 |
| A | 829 | IT2a | 829 | 760 | 491 |
| B | 1432 | GC2a | 1432 | 1223 | 781 |
| B | 1432 | IT2a | 1432 | 1359 | 829 |
