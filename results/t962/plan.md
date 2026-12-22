# T962 · Short locus identifiers

[Issue 565](https://github.com/nmoinvaz/voynich-log/issues/565).
Can a reader recover each printed locus address using the IVTFF short
identifier and the published page index alone? This is a census of
ZL3b-n, IT2a-n, GC2a-n, FG2a-n and CD2a-n in T442's cache. No score
reruns or inference about text identity.

Use the archive's voynich_20261028/data/IVTFF_format.txt, section 6.5
and Annex 1 (document issue 2.0.2). Read every printed locus in file
order, including all types, numbered panels and fRos. Count a record
even if the transliterated text is empty. Ignore comments and text
continuations. Check that the printed page matches the active header.
Reset both page variables at every header.

Encode with that header's literal uppercase `$Q` and `$P`, then the
printed integer in three decimal positions with leading zeros.
Preserve any optional transcriber ID as a separate suffix. Do not
renumber skips. Locator and type have no place in this address.
Recover the page **only** from Y rows of Annex 1. Keep NO rows
separately to detect placeholder or excluded panel references.
Compare the decoded page, integer and suffix to the printed address.
Count repeated keys within a file and keys carrying different
addresses across files. The suffix participates in key comparisons.
Reusing the same address across editions is allowed.

Give file and page counts, affected records by failure reason,
foldout pages and fRos separately. Group pages of a numbered folio
as foldouts if the Annex lists any panels or a NO row for that
folio. Count fRos separately. Missing pages in partial editions
are coverage only. An affected record counts once overall even
when multiple checks fail.

| Rule in order | Verdict |
|---|---|
| Gate miss | control-failed |
| Wrong address, collision or unencodable record | refuted |
| Only an incomplete or ambiguous Annex prevents verification | undecided |
| All printed addresses pass | supported |

A missing or invalid header variable prevents encoding. An explicit
NO-only destination is forbidden. A code absent from the Annex is
unresolved unless the printed page has a demonstrably different code.
A code with multiple allowed destinations is ambiguous.

## Gate

Verify T442 SHA-256 digests and numeric page, locus and P counts.
Compare two parses of all Annex rows, including NO rows. Check
the published anchors f1r AA, fRos ND and f116v TX. Exercise suffixes,
three digits, loss of a leading zero, skipped numbers, panel and
placeholder, absent header, stale header state, collisions within
and across files, and ambiguity on constructed data. A shifted
`$P` must fail an identity check. Commit the gate results before
comparing manuscript addresses.
