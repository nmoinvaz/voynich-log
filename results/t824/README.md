# T824 · Do the same three words repeat on the same lines?

[Issue 427](https://github.com/nmoinvaz/voynich-log/issues/427) · [Plan](plan.md) ·
[Counts](attrition.csv) · [Locus audit](loci.csv) · [Coverage](coverage.csv)

**Supported by the fixed B rule.** Both transcriptions place 89 repeated occurrences
on the same focal line with at least one common partner line on another page.
That covers 74.2% of ZL3b's B occurrences and 79.5% of IT2a's. Every shared focal
occurrence retained at least one partner. Partners beyond the first add no weight.

This measures agreement on recorded occurrences. It cannot identify the
occurrences responsible for a statistical excess or establish that the two
transcriptions are independent.

## Where the counts narrow

| Stage | B | A, descriptive |
|---|---:|---:|
| Original repeated occurrences X, ZL3b | 120 | 48 |
| Original repeated occurrences X, IT2a | 112 | 40 |
| Distinct repeated strings, ZL3b | 54 | 24 |
| Distinct repeated strings, IT2a | 50 | 20 |
| Distinct strings repeating in both | 40 | 17 |
| ZL3b occurrences of those strings | 92 | 34 |
| IT2a occurrences of those strings | 92 | 34 |
| Shared copies at minimum multiplicity per string | 90 | 34 |
| Shared copies at minimum multiplicity per string and P locus | 89 | 34 |
| Also sharing a partner on another page | 89 | 34 |
| Share of ZL3b X | 74.2% | 70.8% |
| Share of IT2a X | 79.5% | 85.0% |

Counts use the original T790 V0 word and page selection independently in each
reading. A slot is one occurrence of an ordered three-word string within a P
line. Its string must appear on at least one other page of the same cell.
Copies can overlap. Pairing each copy with every possible partner would inflate
the count for strings seen on several pages.

In B, most of the difference arises because a string repeats across pages in
only one reading. Once both readings record a repeat, matching its location
costs just one of the 90 common copies. For string 19 in [the locus audit](loci.csv),
four lines agree. ZL3b also records it on f78v.23 and IT2a on f84r.18. These
are unmatched occurrences. The audit cannot say that one moved to the other.

No P locus was [missing](missing.csv) from the other reading's selected pages.
The only [duplicate key](duplicates.csv) was string 8 on f75r.13 in B, with two
copies in each reading. Both copies count. String IDs are local to each cell.
The locus file lists repeated keys only. A zero means no qualifying occurrence
in that reading. A partner list gives common loci on other pages.

## Exact positions and coverage

The [span check](spans.csv) requires identical complete native glyph streams
between readings at each end. Where those streams agree, requiring all three
word spans to coincide removes **no further shared occurrences**. Differences
elsewhere on a line can make it ineligible even if the three local words agree.

| Shared occurrences | B | A |
|---|---:|---:|
| Same focal line and partner line | 89 | 34 |
| Identical stream on focal line | 58 | 20 |
| Also identical word spans on focal line | 58 | 20 |
| Identical streams on focal line and a common partner | 38 | 12 |
| Also identical word spans on both lines | 38 | 12 |

The strict count depends on how often whole lines can be compared. Within
each reading, an occurrence is eligible on both ends if it has a partner on
another page and both lines have comparable streams and native word spans.
The partner need not yet be the same in the other reading. The last column
then requires the same partner locus and matching spans at both ends.

| Cell | Reading | Equal streams / P lines | Eligible focal / X | Eligible both / X | Strict shared / eligible both |
|---|---|---:|---:|---:|---:|
| B | ZL3b | 816/1,383 | 77/120 | 49/120 | 38/49 |
| B | IT2a | 816/1,383 | 72/112 | 47/112 | 38/47 |
| A | ZL3b | 954/1,557 | 26/48 | 14/48 | 12/14 |
| A | IT2a | 954/1,557 | 23/40 | 12/40 | 12/12 |

The strict sample is selected for agreement and cannot replace the original
denominators. Offsets use T798's native glyph units. Unreadable and coded
slots occupy space even when T790 omits them from its word list.

## Checks and reproduction

The [first gate](first_gate.txt) stopped before manuscript loading. My unequal
duplicate fixture had the wrong expected strict count. An extra copy lengthens
the glyph stream on one line, leaving the other line without an eligible partner.
The coordinator approved changing that expectation from two to zero and adding
an equal-stream duplicate case. The matching rule stayed fixed. Commit
`826a744f` preserves the failure. Commit `0e6d864b` records the passing
[fixtures](fixtures.csv) and [gate](gate.csv) before cross-reading comparison.

Both original file hashes, all T790 V0 counts and X, and both T805 B distinct
counts matched. Self-comparisons recovered X. The focal-only mutation failed on
the relocated partner. A second check consumed common copies individually and
looked for a partner on a different page. It agreed on both the main and span
counts. The two checks share the recovered word keys. All eight generated CSV
files reproduced byte for byte. No nulls or other scores were run.

From the worktree root, with the local cache in DATA, run

```sh
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t824_gate.py "$DATA"
nice -n 10 python3 -I -B scripts/t824_audit.py "$DATA"
nice -n 10 python3 -I -B scripts/t824_audit.py "$DATA" --verify
```

Append `--mutate=focal` to the gate command for the deliberate failure. It
must exit nonzero. The audit checks the committed fixtures and anchor counts
before comparing readings.
