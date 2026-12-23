# T1262 plan: independent recount of T721

Written before any count. Read so far: issue #865, T721's plan.md, t721.md, notes.md, finding F811, and the raw format of the two IVTFF files.

## What is counted

ZL3b (primary) and IT2a (beside), from `~/Source/voynich-log/dl/ivtff`. Every number in F811, t721.md and notes.md: pairs, pages, seven-pair totals, expectations, O/E, intervals, p values, the gate table, the per-pair table and the same-glyph table.

## Parse

1. Page lines `<f1r> ...` set the page. Locus lines `<page.n,xTt>` are kept when the locus type letter is P (P0, P1, Pb, Pc, Pr, Pt), in file order.
2. A paragraph opens at `<%>` and closes at `<$>`. A new page also closes it. A P line outside `<%>`..`<$>` continues from the previous P line of the page.
3. Text: `<->` is the gap. `<%>`, `<$>` and `<!...>` comments are dropped, `<~>` is a word break only. `[a:b]` takes the first reading. Braces are dropped. `@nnn;` becomes `?`. Words split on `.` and `,`. Empty words are dropped.
4. Class of a word, from its start: `ch` = C, `sh` = H, then q, o, d, y, s, t, k, p, f; anything else = X.
5. Line pairs: line n and n+1 next to each other in one paragraph on one page.
6. Post-stem pair: both lines have a word before and after their first `<->`. Upper = first word after the first gap on line n, lower = the same on line n+1.
7. Openers: every line pair on pages that have a post-stem pair; upper = first word of line n, lower = first word of line n+1.
8. Last before split: the post-stem line pairs; upper = first word after the first gap on line n, lower = last word before the first gap on line n+1.

## Statistic

- Seven pairs, written upper>lower: y>o, y>d, o>q, d>q, s>q, q>ch, q>sh (classes C and H).
- O: line pairs whose (upper, lower) class is one of the seven. E: sum over pages and the seven pairs of (uppers of class a) x (lowers of class b) / (pairs on the page). Same-glyph: the same with a = b.
- p: 10,000 exchanges of lower words within page, (1 + draws >= O) / 10,001. Null sd: sd of the draws. Cut: smallest total with p < .05.
- Interval: 2,000 whole-page bootstrap draws, sum O / sum E, percentiles 2.5 and 97.5.
- Gate: target round(1.37 x E). 20 trials: exchange within page, then repeatedly swap two lower words of one page, picked at random among the swaps that raise the total without passing the target. Detected when p < .05 against the same null. False positives: unplanted exchanges with p < .05.

## Tolerances

- Exact values (pairs, pages, O, E, O/E, exact gate E, planted total, completed): equal at the printed precision.
- Draw-based values (p, interval ends, null sd, cut, detected, false positives): each is computed in 20 independent replicates with its own seeds. The recount value is the replicate mean; pass when |T721 - mean| <= 3 x replicate sd + half a unit of the last printed digit.
- Values quoted from other tasks (T343 452 pairs and z -2.74, T658 1.37) are checked against findings.csv. The commit named for the gate is checked in git.

## Decision rule (from the issue)

Refuted if the post-stem seven-pair total is at or below its same-page expectation at p >= .05, or its O/E interval lies wholly below the same-page openers' O/E. Supported if every exact value matches, every draw-based value is within tolerance and neither refuting case holds. Undecided if a check cannot run. T721's own verdict table is also applied to the recount.

Steps T721's plan leaves unstated are listed in `unstated.csv` after the counts are committed, and judged under the reviewed code's convention.

## Correction, added after the counts

"Read so far: issue #865" above is wrong: the issue body had not been displayed when this plan was written, and the decision rule in this plan is not the issue's. The issue's rule, which decides the verdict: supported if pair counts, totals and O/E match exactly and every draw-based value is within 3 Monte Carlo standard errors from the recount's own draws; refuted if one fails under the reviewed code's convention, with a concrete case; undecided if a check cannot run. The counting steps and tolerances above are unchanged.
