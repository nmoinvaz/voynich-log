# T1049 · Does an independent recount reproduce T786's hand and language tag agreement?

Written before any tag count. Only file headers were opened (to see the line shape) and the five
older ZL editions were downloaded. The reviewed script was not opened.

## Hypothesis

T786's page-tag counts follow from its stated rule when recomputed from the raw files without its code:

| Id | Claim (from results/t786/README.md) |
|---|---|
| C1 | Every shared A/B assignment agrees across ZL 2b, 3a, 3b and IT2a (L same 197, 197, 196 of 197) |
| C2 | Every shared Davis hand assignment agrees across ZL 2b, 3a, 3b and IT2a (H same 226, 226, 224 of 226; 2 unavailable in IT2a) |
| C3 | Currier's file (CD2a-n) agrees on every language it carries (131 of 197) |
| C4 | ZL 1b, 1c and 1r each show 126 same, 26 switched, 74 unavailable raw H against ZL3b (226 assigned) |
| C5 | CD2a-n lacks 66 assigned language tags (197 - 131) |
| C6 | ZL3b has 30 panels without A/B (227 - 197) |
| C7 | IT2a lacks f116v and fRos headers (225 headers) |
| C8 | ZL3b $H=@ on f115r only, left unassigned |

Out of scope: I and Q columns, illustration-difference table, paragraph-sample table (lines, words), flag
tables. They need the reviewed study inventory or text parsing and are not in the hypothesis.

## Rule (from the T786 plan and README only)

1. Read only page-level header lines. Reference is ZL3b-n.
2. Compare exact panel IDs over the union of headers.
3. Assigned L is A or B. Assigned H is 1 to 5. Absent, unknown, 0, X, Y, @ or other values are
   coverage loss, never a switch.
4. Per source and per tag over the ZL3b-assigned panels: same = both assigned and equal;
   switched = both assigned and different; unavailable = source panel absent or its tag unassigned.
5. Early editions 1b, 1c, 1r are compared on raw H. 2b, 3a and IT2a are compared on H as Davis hands.
6. CD2a-n contributes L only.

## Parse steps the plan leaves unstated (my reading, stated now)

| Step | My convention |
|---|---|
| What is a page header | Line matching `^<ID>\s+<!` where ID has no `.` or `,` |
| Panel ID | Text between the angle brackets, exact string, case kept |
| Tag token | `$X=value`, value ends at whitespace or `>` |
| Repeated header for one ID | Reported as a duplicate; first one used; counts also reported with last |
| Glyph units, apostrophes, `[a:b]`, `{..}`, commas, `<->`, `<~>` | Not needed; no text line is parsed |
| fRos | An ordinary panel ID, no special treatment |
| Grouping of 1b/1c and 2b/3a rows | Each edition counted separately; the grouped row holds if its members are equal |

After the recount I will read the reviewed code. Any convention that differs from mine and changes a
number is rerun under the reviewed convention, labeled so, and listed in the README table.

## Controls (run first, output kept)

1. Synthetic ZL3b/other pair with known same, switched, absent, unassigned (0, @, X) and duplicate
   cases. The counter must return the planted counts.
2. Fault injection on the real files in memory: flip one L and one H in a copy of 2b. The counter
   must report exactly one difference each, at the right file:line.
3. Self-comparison: ZL3b against itself must give same = assigned, zero elsewhere.

If a control fails, report it and do not score.

## Decision

* supported: C1 to C8 reproduce exactly (all counts, every edition separately).
* refuted: any count differs under the reading above and under the reviewed convention. Report the
  panel as file:line.
* undecided: a check cannot run (file missing, hash mismatch).

A difference that disappears only under the reviewed convention is a plan defect, reported in the
unstated-steps table, and does not refute. All counts are exact integers; no Monte Carlo is used.
Anything added after seeing results is labeled exploratory.
