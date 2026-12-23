# T1105 · Rebuild the FG2a input to T811

[Issue 708](https://github.com/nmoinvaz/voynich-log/issues/708) ·
[Published construction check](../t811/mapcheck.md) ·
[Original plan](../t811/plan.md)

Test the file construction only. T811's verdict stands. No panel scores,
seven-pair comparison, ZL opener agreement, CD2a or solver. The base is
55ab942b. The solver revision is 73d38a1c for provenance only.

## Criteria fixed before reading the data

| Check | Exact target |
|---|---:|
| SHA256 of each build | `5b6212d037eae0536c0a74685d17e191ad9ee53c9e261965484f786cad0f5f14` |
| Added flags | 639 |
| Paragraph lines in opener sample | 3919 |
| First token skipped | 22 |
| No opener | 0 |
| Words containing an unreadable unit | 254 |
| All paragraph words | 33233 |

Supported if every target matches and the two byte streams agree.
Refuted on any miss. Undecided if a check cannot run.
Keep failures in checks.csv. Verify saved outputs byte for byte.

## Method

Use Python's standard library and no reviewed imports. Read FG2a-n,
ZL3b-n and IT2a-n from DATA/ivtff and the frozen FG table from
results/t442/t442b_tables.json. Reconstruct twice in memory, including
recomputing the gap union and conversion on each pass. Save input
hashes and aggregate checks only. Never write the served text.

Treat DZ, HZ, PZ and FZ as individual units. Use a question mark for
unmapped units. For a paragraph locus in either reference's drawing
gap inventory, append one flag in the served file. Use the original
locator, markup, whitespace and counting conventions, and list steps
missing from T811's plan as defects in the report. A word can contain
an unreadable unit and still supply the opener if its first unit is
readable. Count words and eligible opening lines separately.

## Toy gate

Before real counts, commit tests of the four digraphs, unmapped units,
gap union with duplicates and distinct pages, an unreadable first word,
an internal question mark, deterministic known bytes and a deliberate
split-digraph failure. A failing mutation must exit nonzero.

## Prior work

Other runners produced T811 and T646. I read T811's published plan,
report and map check. My T866 and T883 inventories covered dependencies.
T1017 listed T811's T442 IVTFF reader. T734 and T757 used T646 routines.
T755 used T742's FG conventions and checked opener agreement. I wrote
T658. After filing I inspected T811's construction and counting
conventions, including the delegated readers, to settle details its
plan did not specify.
