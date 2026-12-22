# T965 · Targets of relative locators

Frozen for [#568](https://github.com/nmoinvaz/voynich-log/issues/568).
IVTFF 2.0 section 7.2(1) places a relative locator's reference at
the previous number on its page. Test whether the previous printed
entry is a reliable shortcut in the partial FG2a and CD2a editions.

## Census

Read all printed loci in native file order from T442's five native
files. Include every type, empty records, foldout panels and fRos.
Ignore headers, comments and continuation text as entries. Keep each
page separate. The units are the records bearing `+`, `*`, `=`, `~`,
`&` or `/` from Table 8. Both `@` and `!` can be predecessors but
neither is a unit.

For each such record numbered n, look up (same page, n minus one)
in the complete file and compare with the immediately preceding
printed record on that page. Preserve printed numbers and order.
Score a match only if both exist and refer to the same record.
Count a failure once, even if both are absent. A relative mark
at number 1 has no valid target.

Distinguish wrong links (a previous entry exists) from no link
(first printed entry on page). Separately flag missing numbered
targets versus targets present elsewhere in file order. Record
`!` on the printed predecessor and on the numbered target
independently. For missing targets list other editions carrying
that page and number. This is a coverage check only. Report per
file, locator and page, including zero failures.

## Decision in order

| Condition | Verdict |
|---|---|
| Gate miss | control-failed |
| Either deciding denominator is empty | undecided |
| More than 1% failures in FG2a or CD2a | refuted |
| At most 1% in each | supported |

Compare integer counts before rounding. ZL3b, IT2a and GC2a are
descriptive. This is a fixed census of a file-order shortcut.
No inference about scribal practice or reader error follows.

## Before counting

Verify T442 hashes, T962 printed inventories by file and page,
and unique page-number keys. Check the locator parser independently
by splitting the identifiers at delimiters. Commit the gate results
before examining real links.

Exercise consecutive, skipped and reordered numbers, a late first
record, page resets, comments, intervening non-P records, empty
records, both excluded locators, every relative locator, the exact
1% cutoff and empty samples. On a planted skip, a mutant that
renumbers records in file order must fail.
