# T1306 plan: recount of T726

Written before any count. Sources read: `results/t726/plan.md`, `t726.md`, `notes.md` and finding F821.
No T726 or T721 script, JSON or log, and no other task's script, is read before the blind first pass is pushed.

## What is counted

ZL3b and IT2a from `dl/ivtff`, one code path. Unit tables, label pairs, the seven opening pairs
(y>o, y>d, o>q, d>q, s>q, q>ch, q>sh, upper>lower), exchange null, page bootstrap, paragraph openers
(label pages and all pages), label under nearest paragraph line, per-pair and same-glyph tables,
variants, per-type table, chain permutation, calibration and power gate.

## Parse steps (blind reading)

1. A locus is a line with a header `<page.N,MT>`: M the marker, T the two-character type. File order.
2. Label: T starts with L. Paragraph: T starts with P.
3. Text: `[a:b]` becomes `a`; every `<...>` is removed (so `<->` neither joins by choice nor breaks);
   `{` and `}` are removed; comma becomes `.`. The first non-empty `.`-token is the word.
4. The word is readable only if all a-z.
5. Class of the first glyph: `ch` = C, `sh` = H, `cth ckh cph cfh` = X, then q o d y s t k p f as
   themselves, anything else X.
6. Label pair: two readable label loci adjacent in the page's locus list, same type. Stratum: page.
7. Openers: consecutive P loci of one page within one paragraph (`<%>` opens a paragraph, `<$>` closes
   it), both first words readable.
8. Label under line: readable label with an earlier P locus on the page; upper is the nearest one's first
   word; unit dropped if that word is unreadable.
9. Expected total: per stratum, sum over the seven pairs of (upper count x lower count / pairs).
10. Exchange p: lower classes shuffled within stratum; (1 + draws >= observed) / (1 + draws).
11. Interval: resample strata with replacement, sum O / sum E, percentiles 2.5 and 97.5, linear.
12. Variants: strata (page, type); adjacent in the label-only sequence with same type; adjacent loci,
    type ignored. Unreadable labels break chains.
13. Chain permutation: permute classes inside each maximal chain of pairs, recount.
    Calibration: 200 permuted sets, each with a 1,000-draw exchange null.
14. Gate: 20 within-page exchanges of the lower classes, then lower classes swapped inside a page,
    one hit at a time, until the total is round(1.37 x E). Counted if exchange p < .05.

## Draws and tolerances

`random.Random` only (standard library), so no draw stream is matched.

- Exact values (counts, expected totals by formula, O, E, O/E): equal after rounding to the printed digits.
- p: recount from 100,000 draws (openers 10,000). Tolerance 3 x sqrt(p(1-p)/N), N = T726's draws
  (10,000), p = (hits+1)/(draws+1), plus half a unit of the last printed digit.
- Interval bounds: recount = mean of 40 independent sets of 2,000 draws; SE = their standard deviation.
  Tolerance 3 SE plus half a printed unit.
- Chain mean total: 3 x sd of totals / sqrt(10,000) plus half a printed unit. Chain p as p above.
- Null sd: recount over 100,000 draws; SE = sd of the sd over ten blocks of 10,000. 3 SE plus half a unit.
- Cut (smallest total with p < .05): recount from 100,000 draws; SE = sd of the cut over ten blocks of
  10,000; 3 SE (zero SE means exact).
- Gate detected and false counts of 20: rate r = (k+0.5)/(201) from 200 own trials; 3 x sqrt(20 r(1-r)).
  Completed count the same way.
- Calibration fires of 200: 3 x sqrt(200 r(1-r)), r from own 200 sets. Calibration mean O/E: 3 x sd of
  set O/E / sqrt(200) plus half a unit.

## Deciding rows

Deciding, both readings:

- unit table (loci, label loci, label pages, unreadable, pairs, pages, opener pairs, label-under-line
  units and pages);
- primary label row, both opener rows, label-under-line row (pairs, pages, O, E, O/E, interval, p);
- per-pair and same-glyph tables for labels and openers;
- gate (pairs, pages, exact E, null sd, cut, planted total, completed, detected, false) and testable;
- the verdict word.

Not deciding, still compared: variants, per-type and by-marker breakdowns, chain permutation and
calibration (labeled exploratory by T726), and every post-stem number. Post-stem is T721's unit set; the
files read here do not define it, so it is counted only after the blind pass, from T721's code.

## Decision rule (issue #909)

`supported` if every deciding value matches. `refuted` if one fails under the reviewed code's
convention, with a concrete case. `undecided` if a check cannot run.
