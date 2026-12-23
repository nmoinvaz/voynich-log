# T1021 plan: independent recount of T927's file-order census

Written before any count. Sources used to write it: `results/t927/README.md` and the rule texts of
T927, T658 and T707 in `tasks.csv`. The task cites "the rule on #530". Task T530 in `tasks.csv`
(revisions that keep first and last glyph) has no bearing on opener pairs, so the rule used is the
three task rows above. This is listed as an unstated step in the README. One line of
`results/t927/records.csv` was seen by accident while looking for the record kinds; it is not used.

## Hypothesis

T927's census follows from its stated rule when recomputed from the raw files with standard-library
code written fresh. Claimed values:

| Reading | Edges | Interrupted | Intervening records | Edges skipping P |
|---|---:|---:|---:|---:|
| ZL3b-n | 3,311 | 38 | 39 | 1 |
| IT2a-n | 3,277 | 37 | 38 | 0 |

Pages: f11v 1 (ZL) and 0 (IT), f49v 23 and 23, f75v 5 and 5, f76r 9 and 9. Every intervening record
is a label. Every IT interrupted edge is also interrupted in ZL with the same endpoint locators.
f75v has one edge from record 7 to 10 spanning two labels, counted once. ZL has no f84v.50 in its
stream; it sits between f84v.49 and f84v.51 and is a P record. T707 bins (interrupted / edges):

| Bin | ZL3b | IT2a |
|---|---:|---:|
| First to second | 4 / 711 | 4 / 717 |
| Second to third | 4 / 649 | 4 / 648 |
| Middle | 26 / 1,459 | 25 / 1,420 |
| To last, after earlier bins | 4 / 492 | 4 / 492 |

## Favors, refutes

- Favors: every figure above reproduces exactly under the pre-fixed reading below.
- Refutes: one figure differs under the reviewed code's parse convention, shown by a concrete
  edge as file:line.
- Undecided: an edge set cannot be built from the plan without choices that change the counts and
  the reviewed code cannot be read.

## Reading (primary, fixed now)

1. Record: every non-comment line starting with `<` that has a locator `<page.N,Xyz>` or
   `<page.N;...>`. Page headers (`<f1r>`, `<fRos>`) and `#` lines are never records. Position
   character X in `@ + * = & / ~ !`, type character y (P, L, R, C, ...). File line number kept.
2. Paragraph: opens at a P record whose position is `@` or `*`, or on a page change. It continues
   over `+P` and ends at `=P`. Records of other types between P records neither open nor close it.
3. Text: drop `<...>` tags (`<%>`, `<$>`, `<!...>`); treat `<->` and `<~>` as word breaks; drop
   `{` and `}` keeping content; replace `[a:b]` with `a` (nested braces handled first); split words
   on `.` and `,`.
4. Line retained: first word is nonempty and matches `[a-z]+`. Other P lines are dropped from the
   stream (counted as skipped P when they lie between two edge endpoints).
5. Opener class of the first word: `ch`, `sh`, then bench gallows `cth`->t, `ckh`->k, `cph`->p,
   `cfh`->f, then first letter in q o d y s t k p f, else `other`.
6. Edge: two consecutive retained lines of one paragraph (dropped lines are bridged). No filter on
   a != b.
7. Interrupted: at least one non-P record in file order between the endpoints. Record kind and page
   kept; an edge counts once however many records it spans. Skipped P: dropped P records between
   the endpoints, counted apart.
8. T707 bins on retained-line index i (upper line, 1-based) in a paragraph of n retained lines:
   i = 1 first to second; i = 2 second to third; i in 3..n-2 middle; i = n-1 with i >= 3 last.
   Each edge falls in one bin.

## Sensitivity set (pre-listed, exploratory if used)

- S1: edges only when opener class a != b.
- S2: split paragraph at dropped lines (no bridging).
- S3: `[a:b]` takes `b`.
- S4: first word is the first word that matches `[a-z]+`.
- S5: `{}` content removed instead of kept.

## Decision procedure

1. Run the primary reading. If edge totals equal 3,311 and 3,277, score all claims.
2. If totals differ, try S1 to S5 singly and in pairs to find which unstated step matters.
   Then read the reviewed scripts (allowed after the recount), adopt their convention as the
   "reviewed convention", rerun, and judge the numbers under it. Every such step goes in the
   unstated-steps table. An unstated step is a plan defect, not a failing check.
3. Verdict as in the task rule, read under the reviewed convention. No Monte Carlo and no null
   means are involved. Two runs must be byte-identical.
