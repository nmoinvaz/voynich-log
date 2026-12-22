# T975 plan · independent recount of T965 (#578)

## Rule (from #578, fixed before running)

Rebuild, from `results/t965/README.md` and the rule on #568 only, every printed locus of FG2a,
CD2a, ZL3b, IT2a and GC2a in native order, the units bearing a relative locator `+ * = ~ & /`,
the same-page n-1 for each, the immediately preceding printed locus, and each unit's failure.

Verdict: `supported` if every count reproduces exactly, by file, locator and page; `refuted` if
one fails under this reading, with a concrete case; `undecided` if a check cannot run.

## Order

1. Commit this plan.
2. Write `scripts/t975_recount.py` and run it. It reads only the five transcriptions.
3. Only then read T965's CSVs and scripts, and write `scripts/t975_compare.py`.
4. Run both stages twice and require byte-identical outputs.

Already read before this plan: the README, the rule and comments on #568, and the first three
lines of each data file. No T965 script or CSV.

## Parse defaults

| # | Step | Default |
|---|---|---|
| 1 | Input lines | UTF-8, split on newline, 1-based; `#` lines are not loci |
| 2 | Locus | `<page.number,locator type>` at line start; page is any name, fRos included |
| 3 | Wrapped line | a text line ending `/` with a `/` continuation is one locus; flagged |
| 4 | Printed locus | every locus line, whatever its type or text, empty included |
| 5 | Unit | locator is one of `+ * = ~ & /`; `@` and `!` are not units but can precede or be a target |
| 6 | Page | page name from the locus itself; a locus outside its header's page is flagged |
| 7 | Target | the locus of the same page numbered n-1, anywhere in the file; none for n = 1 |
| 8 | Repeated key | a repeated page and number, or a non-numeric number, is flagged |
| 9 | Preceding | the previous locus line of the same page |
| 10 | Link | no preceding locus: no link; preceding number n-1: correct; else wrong |
| 11 | Failure | wrong or no link; each unit once; target then split into missing or elsewhere |
| 12 | 1% limit | exact integers: a file exceeds it if 100 x failures > units |
| 13 | Other edition | a missing page and number is looked up in the other four files |

## Not recomputed

T965's gate (digests, T962 inventories, fixtures, the renumbering mutant) is outside this rule.
Input SHA-256 digests are recorded.

No decoding of the manuscript is attempted.
