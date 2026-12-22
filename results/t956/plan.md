# T956 · Can hand studies use whole paragraphs on f115r?

Frozen for [#559](https://github.com/nmoinvaz/voynich-log/issues/559).
T786 reports a page-level `$H=@` on f115r. T689 left that B page out of
the hand cells. Test whether IVTFF 2.0 section 6.8 supplies an unambiguous
hand for every paragraph in each of ZL3b-n, IT2a-n and GC2a-n.

## Fixed census

Process f115r separately in each file, in file order. Read the literal
page variable including `@`. Start unset for `$H=@`. Apply an inline
`<@H=n>` to its entire locus even if it occurs after text. Retain
the value until another tag changes it, `<@H=@>` unsets it, or a
new page starts. Process non-P loci for this purpose. Ignore comments
and repeated identical settings. Flag malformed or conflicting settings
and treat the state as unknown until a valid setting. Flag a missing or
incompatible header. Hands 1 through 5 are known.

Use every numeric P record, including empty and unreadable records.
Start a paragraph at the first P, at an explicit `<%>`, or after the
previous P's `<$>`, following T794's explicit mode. A locator `@`
alone does not trigger a split. A paragraph is recoverable when every
one of its P records has the same known hand. Count native T442 tokens
without filtering or translating, with its first alternatives, retained
brace contents, and breaks at dots, commas and both drawing gaps.
Keep T689's filtered ZL counts separate.

Report hand runs on consecutive P records, tag locations including
non-P changes, unresolved records, paragraph membership and totals
by hand under line and whole-paragraph assignment. The three files
are metadata witnesses. Agreement cannot establish independent
readings or actual authorship. No study scores are rerun.

## Decision in order

| Condition | Call |
|---|---|
| Gate miss | control-failed |
| Any paragraph contains two or more known hands | refuted |
| Complete unambiguous coverage, every paragraph recoverable and at least two P hands in each file | supported |
| Otherwise, including missing coverage or conflicts | undecided |

This is a census without a power estimate.

## Gate before real assignment

Verify the T442 digests and inventories. Recover T689's list of B pages
without a hand from numeric P pages and their headers for ZL and IT.
Reproduce T729's aggregate count of two GC inline hand tags on P lines
without extracting their assignments. Commit the gate before reading
hand values or positions on f115r.

Require synthetic switches at a head and inside a paragraph, repeated
settings, unsetting, a setting after text, carry from a non-P locus,
conflicts, invalid values, comment lookalikes, page reset, a locator
without a start mark and an end-only split. A mutant that applies
the setting one locus late must fail. Check all three decision words.
