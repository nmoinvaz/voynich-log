# T1052 plan: independent recount of T824

Issue #655, branch runs/i655-t1052 from origin/main (fbb53fd0). Runner surface-laptop-4,
Python 3.10 standard library, one process, below-normal priority. Frozen before any check.
Recounts T824 (#427, F910) from its README, plan and issue rule, plus the T790 plan and
report (#393) for what "V0" means. T824's scripts are not read or imported until the
recount and compare are done.

## Inputs

`dl/ivtff/ZL3b-n.txt` and `dl/ivtff/IT2a-n.txt` (the T790 files). No other data.

## Rule to recount

Per reading and per cell (B decides, A beside):

1. Slots (T790 V0). Pages with `$L` A or B, `$Q` not T and at least 40 words in P lines.
   A slot is one three-word window inside one P line (no window crosses a line break;
   overlapping windows all count). X = slots whose exact ordered triple also occurs on a
   different page of the same cell in the same reading.
2. Repeated multiset: the X slots, keyed (page, numeric P locus, ordered triple).
3. Shared strings: triples that have an X slot in both readings; copies per triple at
   min(ZL count, IT count); sum over triples.
4. Shared keys: intersect the two repeated multisets at minimum multiplicity per full key.
5. Shared partner: keep a common key only if its triple is also common (in that same
   intersection) on at least one other page. Each copy counts once whatever the number of
   partners.
6. Shares: step 5 count divided by each reading's own X, missing loci kept in the
   denominator. B supported if both exceed 1/2.

## Verdict (the issue's rule)

* supported: B X is 120 (ZL3b) and 112 (IT2a); distinct strings repeating in both 40;
  common copies by string 90; same-key and shared-partner count 89; A is 48, 40, 34
  (strings 17, copies 34, same key 34, partner 34), all exact.
* refuted: any of these fails under the stated reading, with a concrete case as file:line.
* undecided: a check cannot run.

Also compared beside, not verdict-bearing: distinct repeated strings 54/50 (B) and 24/20
(A); occurrences of the shared strings 92/92 (B) and 34/34 (A); one duplicate key
(two copies of one triple on f75r.13 in both readings); no missing P locus; shares 74.2%,
79.5% (B) and 70.8%, 85.0% (A). T798 whole-line glyph-stream spans (38 and 12) are not part
of the verdict and are not attempted unless the main counts pass first; if run they are
labeled fitted.

## Parse conventions taken before running (default pass, blind)

The plan states that words are `[a-z]+` tokens of P lines after bracket variants, braces
and tags are resolved, and that `.` and `,` split words. Unstated steps get these defaults:

| # | Step | Default |
|---|---|---|
| 1 | P line | locus type begins with `P` after the comma, e.g. `+P0`, `*P0`, `@P0`, `=Pt`; locus number is the integer after the last `.` before the comma |
| 2 | Page | the header folio name (`f75r`, `f67r1`), so `f67r1` and `f67r2` are different pages |
| 3 | Page header | `$Q`, `$L` read from the header comment of the page |
| 4 | Comments `<!...>` | removed, no separator |
| 5 | `<->` and `<~>` | word separators like `.` |
| 6 | Other tags (`<%>`, `<$>`, `<@H=n>`) | removed, no separator |
| 7 | `[a:b]` | first reading |
| 8 | `{...}` | braces removed, content kept |
| 9 | Chunks with `?` | dropped as unreadable, no barrier (T813 V1-V4 are the variants that add barriers) |
| 10 | Remaining text | `[a-z]+` tokens of each chunk, so `'`, `@`, digits and `;` split a chunk |
| 11 | 40-word test | counted after steps 4-10 over the page's P lines |
| 12 | Page identity for "another page" | different header folio name |

Anchors that pin these (T790 report, published digits): ZL3b 173 pages, B 59 pages /
12,176 words / 9,425 slots, A 114 / 11,194 / 8,087; IT2a B 59 / 12,124 / 9,373, A 114 /
11,081 / 7,974. If the blind pass misses an anchor, I toggle one convention at a time,
record which toggle restores it, and list that convention as fitted in the README.

## Checks

1. Blind pass: counts and X for both readings and cells.
2. Compare the blind pass to the published numbers; log each failing case as file:line in
   `checks.csv`.
3. Negative controls: (a) self-match of each reading recovers its own X as the shared
   count; (b) a copy of the IT2a repeated multiset with one B key relocated to another
   locus lowers the same-key count by exactly one and leaves the string count unchanged;
   (c) a string-only matcher (ignoring page and locus) gives 90 where the keyed matcher
   gives 89, if the real numbers hold; (d) drop one common slot from one reading and the
   count falls by exactly one.
4. Toggles per unstated convention, each rerun with its effect on 120, 112, 89, 40, 90,
   48, 40, 34 recorded in `unstated.csv`.
5. Run twice; outputs byte-identical.

## Files

`scripts/t1052_recount.py OUTDIR` (counts and X, shared counts, toggles), `scripts/t1052_compare.py
OUTDIR` (anchors, controls, cases), `results/t1052/{plan.md,checks.csv,unstated.csv,README.md}`.
