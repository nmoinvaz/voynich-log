# T748 · Dating ZL doubtful spaces

[Issue 351](https://github.com/nmoinvaz/voynich-log/issues/351).
Freeze the [source manifest](sources.md) and rule before measuring
agreement. This is a provenance audit. No manuscript interpretation.

## Fixed sample and gate

Rebuild T744's 227 selected loci from ZL3b and GC2a. Require all 261
shared marks and exact agreement with T744's pooled shared row for
line, gap and GC mark totals. Include every ZL comma on these lines,
even where GC2a has no boundary. Verify native-to-atomic offsets for
every locus and check the ZL3b self-match.

First commit a gate based on synthetic records with known marks, plain
edges, joins, a moved mark, a duplicated sequence and an omitted line.
Test high codes, ligatures, alternatives, editorial comments, fillers,
overlapping matches, reading codes, endpoints and the two decision
cutoffs. Require all fixtures, file digests and the frozen inventory
to pass. Deliberately corrupt inputs and require failure. Commit the
gate before matching any historical edition. Recheck it on the run.

## Alignment

As in T744, require a unique contiguous occurrence of the full unspaced
native sequence anywhere in one source record. Never search across
records. Ignore boundary positions in locating the sequence. Compare
at the number of native EVA units to the left, treating each high code
as one unit. Use T442 primary readings for IVTFF. Strip markup, keep
ligature contents, preserve case. For the interlinear, drop brace
comments and ! alignment fillers. Keep % and unreadable symbols as
barriers. Parse punctuation as documented in E6, with a comma for
a doubtful boundary and a period for a plain one. Do not bridge
internal drawing breaks. Never use fuzzy matching or vary a reading
to recover a comma.

Each interlinear code is a separate witness, including H and Z.
Report the union by edition, with a mark if any uniquely matching
witness has a comma. List duplicates and misses by witness. Record
the full per-site result, distinguishing a comma, a period, no cut,
ambiguous and missing. Give coverage and share over the full denominators.
Editions and witnesses can overlap. Do not count them as independent.

## Decision

Of the fixed 261 shared marks, call separate by rule if at least
50% have positive pre-Claston evidence in any audited edition.
Call compatible with copying only if at least 90% have documented
absence in an earlier pre-Claston ZL line source, with no earlier
positive record. Missing, ambiguous and uncovered sites never count
as absences. No complete pre-Claston ZL edition is available here.
An isolated earlier Z code in an interlinear is evidence about
that reading alone. Otherwise call undetermined. Neither chronology
alone nor a later match establishes copying or independence.
