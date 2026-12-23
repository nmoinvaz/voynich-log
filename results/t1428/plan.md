# T1428 plan: independent recount of T049

Written before any count. Runner: Fly sprite voynich-sprite1 (not the named laptop); Python 3 standard library, one process, nice 10.

## Question
Do T049's logged values (results/t049.md, F080) follow from T049's stated rule when rebuilt by a reader who did not write it?

## Inputs allowed before the first count
results/t049.md, T049's tasks.csv row, F080, STRUCTURE.md, the ZL3b file `dl/ivtff/ZL3b-n.txt`.
Not opened before the counts are written to results/t1428/: scripts/t049_change_types.py and anything it imports.
Nothing is committed on this sprite, so "committed" means: the first-pass count files (`pass1_*`) are written and left unchanged before the reviewed code is read.

## Rule as stated
- ZL3b pages with `$L=A` and `$L=B`; words per page.
- One-edit pairs (edit distance 1 on glyph units, identical words excluded):
  adjacent words (offset 1) and words 10 to 50 apart (offset 10..50), same page.
- Change type: substitution or indel, at start, middle or end: six types.
- Per language: pair counts, share of each type among adjacent and among far pairs, ratio adjacent/far, chi-square of the 2 x 6 table (5 df).
- Call: adjacency-specific only if a type's share differs by more than 2x and p < .001 (chi-square 5 df > 20.515). Otherwise not specific.

## Unstated steps and my first-pass choice (P0)
Fixed here, before counting. After the first pass I read the reviewed code and rerun under its convention where it differs.

| Step | P0 choice |
|---|---|
| Glyph units | cth ckh cph cfh ch sh are one unit each; `@NNN;` codes are one unit each |
| Word separators | `.` and `,` split; `<->` and `<~>` split |
| `[a:b]` | first alternative |
| `{...}` | letters kept (committed loader); a second pass deletes the whole brace (logged-era loader) |
| Apostrophe | dropped |
| `?` | kept as a unit |
| `<!...>`, `<%>`, `<$>` | removed |
| Lines | every locus line of the page (paragraph, label, ring, circle), in file order |
| Adjacency | words flow across line breaks within the page |
| Pages | only pages whose header has `$L=A` or `$L=B`; others excluded |
| Indel position | leftmost deletion index in the longer word |
| Substitution position | index of the differing unit; one-unit words count as start |
| Start / end / mid | index 0 / last index / otherwise |
| Share and ratio | share = count / total of that pair set; ratio = adjacent share / far share, unrounded |
| Rounding | exact fractions, half up, to the printed digits |

## Tolerances (no draws, nothing Monte Carlo)
All values are exact counts or functions of counts, so tolerances are zero at the last printed digit.

| Value | Printed digits | Tolerance |
|---|---|---|
| Adjacent and far pair counts (A, B) | integer | exact |
| Type shares (6 types x adjacent/far x A/B) | 0.1% | exact at 1 decimal |
| Ratios (6 x A/B) | 2 decimals | exact at 2 decimals, from unrounded shares; a match only from rounded shares is reported as a flagged unstated step |
| Chi-square (A, B) | 1 decimal | exact at 1 decimal |
| Table row order (by adjacent share, descending) | order | exact |

## Deciding rows
Pair counts (4), shares (24), ratios (12), chi-squares (2), and the call (chi-square below 20.515 and every ratio inside 0.5 to 2 in both languages).
Row order is checked but does not decide.

## Verdict rule
- supported: every deciding value matches under the stated reading and the call follows.
- refuted: any deciding value fails under that reading; the failing case is listed as file:line in checks.csv.
- undecided: a check cannot run.
- Loader: if the values match only with `{...}` deleted, judge under that loader and report the keep-letters values beside them.
- Any variant tried after seeing the first pass is exploratory and labeled so.
