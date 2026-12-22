# T824 · Do both readings place repeats on the same lines?

[Issue 427](https://github.com/nmoinvaz/voynich-log/issues/427), frozen at `e1c8e643`.
This is a descriptive transcription audit. The aggregate repeat counts are known.
B decides. A is reported separately. Pooled is a gate only.

## Fixed rule

Use T790 V0 separately in each reading. A window is one occurrence of an ordered
three-word string on one P line, after the original filters. It counts toward X when
the same string occurs on another page of the cell. Preserve all occurrences,
including overlapping ones. Key by page, numeric P locus and exact ordered words.

1. Report the original X and the number of occurrences whose string repeats across
   pages in the other reading. For the shared-string count take minimum multiplicities
   per repeated string, ignoring location.
2. Intersect the two repeated multisets at minimum multiplicity per full key.
3. Keep a common key only if the same triple is common on another page. Count its
   copies once each regardless of the number of partners. This gives the same result
   as intersecting all windows first and testing for another page second.
4. Divide by each original X. Keep missing loci in those denominators. Supported if
   both B fractions strictly exceed half, refuted if neither does, mixed otherwise.
   Report duplicate keys and unmatched P loci, distinguishing missing lines from
   selected-page or token coverage. This does not identify which occurrences account
   for a statistical excess or establish independent replication.

## Span check beside the decision

Use T798's whole-line native glyph stream with codes atomic and omitted slots
retained. A span is a zero-based half-open interval on that stream. Where T790
joins across a separator recognized by T798, keep the main window but require
each word to be a single native span for the stricter comparison. Report coverage
on the focal line and on both ends within each reading. Repeat the intersection
with the three ordered spans in the key, requiring identical streams across readings
at both loci. Offsets need not agree between different pages.

## Gate

Commit the plan, then commit the gate, fixtures and passing results before any
comparison between real readings. Check the T813 V0 hashes, the entire selected
line sequence against T790, all V0 page, word and slot counts and X, and T805's
B distinct counts. Require self-matches to recover X. Test paired synthetic files
with shared repeats, a relocated partner with unchanged X, unequal duplicates,
multiple partners, changed boundaries, missing lines and offset changes. A matcher
that accepts the focal line alone must fail. Stop and report on any failed gate.
No further scores or ledger changes. Regenerate all audit tables and compare bytes.
