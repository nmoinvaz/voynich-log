# T783 · Stability of star comments and plant identifications

[Issue 386](https://github.com/nmoinvaz/voynich-log/issues/386).
Audit only. Freeze the units before comparing editions. No vocabulary,
text scores, nulls or plants from either study will be run.

| Reference | Units | Rule |
|---|---:|---|
| T781 point count | 214 | Unambiguous seven versus eight |
| T781 center dot | 191 | Nondark star, dotted or unmarked, eligible page |
| T782 scored pairs | 14 | Both endpoint notes support the fixed assignments |
| T782 candidates | 18 | Include the four nearby pairs for comparison |

Use the ZL3b units from T781's comment parser and design only. For
the earlier 1b layout take the first P locus following the comment.
Verify that rule independently against 3b's marked starts before
comparing. For marked editions require the paragraph start flag.
Match by folio and paragraph start locus, never by position in a list
with missing rows. Keep first-paragraph and unmatched-page exclusions.
Reapply the dot page rule including the original denominator. Retain
ambiguous point notes in the dot pool. A missing or ambiguous target,
an unmatched start or a failed eligibility rule drops the unit.
Count a changed class once. Report first appearance of the entry and
of its present class separately in chronological order of cached ZL
editions. Textual changes without a class change stay descriptive.

Use the archived T782 pairs and spacing decisions. The issue originally
cited candidates. Only the scored pairs decide, as agreed on #386.
Match plant notes to the folio, including continuation lines. Use
case-insensitive whole group terms after removing brackets and
normalizing whitespace. Primulaceon represents the primula group.
The note on f27r says Asarium Europeum. Freeze that endpoint as written
for stability. Show literal support for the arum group separately,
including on ZL3b. Never silently treat Asarium as Arum. A missing note
drops a pair. A note that no longer names the frozen assignment changes
its class. When both apply, count a drop only. Preserve alternatives
and spelling differences in the audit.

Inspect all cached IVTFF files for either record type. Report absence
separately from a conflicting reading. An edition with no record of a
feature supplies no comparison for that feature. Give the hypothetical
loss and no disagreement flag. Link source URLs, acquisition dates,
edition dates where available and SHA-256 digests.

Flag strictly above 5% changed plus dropped, separately per deciding
denominator. First appearance means earliest surviving evidence in
these cached editions. It does not establish authorship or independent
agreement. Verify reference counts, label ambiguity, missing entries,
the exact threshold, unsupported names and alignment with deliberate
faults before trusting the tables.

## Alignment amendment before comparisons

The first gate failed on 3b. Taking the next P locus after a comment
gave 242 records against T781's 233. Nineteen comments preceded a
continuation. Discarding them immediately left only 223 records.
For example, f103r.42 ends the previous paragraph and the star above
that line belongs to the next marked start, f103r.43, under T781.

With the change approved on #386, use the latest star before a marked
start in marked editions. In 1b use the next paragraph start inferred
from the previous paragraph end or start of page. Require this second
method to reproduce T781's 3b comments and keys exactly before comparison.
Record delayed, superseded and unused comments separately. Preserve
both original failed checks in the alignment report.
