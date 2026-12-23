# T1531 plan: recount of T730

Written and committed before any count. Read so far: results/t730/ (report, plan, notes, one gate JSON),
the reports of T721, T724 and T708 with their plans and notes, the T730, T724, T721, T708, T658, T705,
T343, T348, T357, T358, T371, T434 and T796 rows of tasks.csv, findings F840 and F887, and only the
top docstrings of t730_nosplit, t724_partners, t721_post, t708_glance, t358_vertical_echo,
t343_stem_columns, t348_vertical_avoid, t357_null_audit, t705_break, t658_screen, t658_pairs and
t328_gap_junction. So the logged values are known to the runner before the count.

## Data

`~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` (sha256 bf5b6d4a...beccafc) and `IT2a-n.txt`
(7f27a8b0...3f536fb5). Both equal sources/ivtff.csv of the research checkout.

## Parse (blind pass, natural readings)

1. Text lines are loci whose type starts with P. Page is the IVTFF page name.
2. `<%>` or a preceding `<$>` or a new page starts a paragraph; `<$>` ends it.
3. `<!...>` comments and other tags are removed, except `<->`, the split. `<~>` separates words and is
   not a split. `[a:b]` takes a. Braces are removed and their letters kept (the committed convention).
   `@nnn;` is one unknown glyph. `.` and `,` both separate words.
4. A line has a split if a `<->` has a word before it and a word after it. The lower word is the first
   word after the first such split.
5. Classes by first glyph: q, ch, sh, o, d, y, s, t, k, p, f, other. cth, ckh, cph, cfh go with t, k,
   p, f.
6. Units: lines n, n+1 consecutive, same page, same paragraph, n without a split, n+1 with one.
7. Partner (ii): first word of line n. Partner (i): the word of line n whose glyph span covers the
   start offset of the lower word. Glyphs: ch, sh and the four bench gallows count one; spaces and the
   split count none. A unit with no covering word is dropped from both partners.
8. Seven pairs (upper>lower): y>o, y>d, o>q, d>q, s>q, q>ch, q>sh.
9. Expectation: sum over pages of n(upper=x) n(lower=y) / n. Null: 10,000 exchanges of lower words
   within page, random.Random(730), p = (1 + draws >= observed) / 10001.
10. O/E interval: 2,000 whole-page bootstrap draws, random.Random(730), percentiles 2.5 and 97.5.
11. Gate: 20 fresh exchanges; in each, random within-page swaps that raise the total without passing
    round(1.37 E), until the target or no such swap. Completed: target reached. Detected: p < .05.
    False: unplanted exchange with p < .05. Cut: the smallest total with p < .05. Testable at 16 of 20.
12. Reference: every non-first word of line n+1 and the word of line n covering its start, both lines
    without a split, same paragraph, on the unit pages; lower words exchanged within (page, fifth of the
    line by word index, parity of the lower line's number on the page), no self-matches possible within
    a stratum. "Pages" for this row is reported both as pages and as strata.

No step depends on set order.

## Tolerances (fixed)

| Value | Tolerance |
|---|---|
| counts of units, pages, pairs, observed totals, exact expectations, targets, same-glyph O and E, per-pair O and E | equal at the printed digits |
| O/E point ratios and verdict words | equal at the printed digits |
| completed, detected, false (of 20) | 4 sqrt(SE_t^2 + SE_o^2) + 0.5, in trials; SE = 20 sqrt(p(1-p)/20); at 0 or 20 in either run both SE from pbar = (k_t + k_o + 1)/42 |
| p | 4 sqrt(SE_t^2 + SE_o^2) + 0.00005; SE = sqrt(p(1-p)/10000); at 1 or the floor in either run both SE from the pooled value |
| interval ends | 4 sqrt(2) SE_q + 0.005; SE_q = half the gap between the bootstrap quantiles at p -+ sqrt(p(1-p)/2000) in the recount |
| null sd | 4 sqrt(2) sd / sqrt(20000) + 0.005 |
| cut | 4 sqrt(2) SE_q + 0.5, SE_q from the recount's null at the 95% quantile, 10,000 draws |

F840's values are judged the same way at their printed digits.

## Which rows decide

Deciding: every value F840 or the issue names (unit and page counts in both readings, (i) and (ii)
observed, expected and p on ZL3b, T708 reference observed, expected, O/E, interval and p on ZL3b), every
cell of the power-gate table, the O/E, interval, total and p cells of both observed tables, the unit
sentences under each heading, the gate outcomes and the call. Not deciding: per-pair O/E and same-glyph
tables (descriptive in T730's plan), still compared and reported.

## Decision rule

Supported if every deciding value matches and the gate outcomes and the call follow. Refuted if a
deciding value fails, with the concrete case. Undecided if a check cannot run. Steps the report and task
row leave unstated are, after the blind pass is pushed, taken from the reviewed code, listed in
unstated.csv, and the numbers judged under them.
