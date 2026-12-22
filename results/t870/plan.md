# T870 plan

Independent recount of T854 (F948). Written before any check was run. Inputs read: results/t854/plan.md and
README.md for the rule; results/t854/score.json and placebo.json only as the numbers to compare with.
`scripts/t854_carry.py` was read once for set iteration and the gap parse (as the task allows) and is not imported.
My code is `scripts/t870_recount.py`.

## Hypothesis

T854's runs, near pairs, mean residual product, r and next-page placebo follow from its stated rule when the rule
is rebuilt from the words of ZL3b-n.txt and IT2a-n.txt alone.

## What favors it over the strongest alternative

Alternative: the published numbers depend on a fill the plan leaves open or on a loader quirk (a join across a
drawing gap, a bracket pick, a page grouping), so a fresh reading of the plan lands elsewhere. Favoring: an
independent reader, using only the plan's words, gets the same pairs and mean product to the last pair, and an
r within shuffle error. A near miss in pairs (not exact) would favor the alternative.

## My reading of the rule (every choice written before running)

1. Lines: loci whose type is P (`<fNN.N,[@+*=&~/!]P?>`), all pages, with or without a Currier language.
2. Text per locus: drop `<!...>` comments and all other `<...>` tags except `<->` and `<~>`; `<->` and `<~>` are
   word spaces (also when written with no dot beside letters); `[a:b...]` takes a; `{}` and `'` are dropped;
   `.`, `,` and spaces separate words. A word that is empty after this, or holds `?`, keeps its place and has no runs.
3. Glyph units: `@nnn;`, cth/ckh/cph/cfh, ch, sh, else one character.
4. Words are numbered 0.. down a page in reading order across lines and gaps. A page is the folio id before the
   dot in the locus; pages are taken in file order of first appearance.
5. A run is a maximal run of `e` units in a word. Mark = 1 if length >= 2. Frame = (word with each e run as one
   unit, index of the run). Residual = mark minus the mean mark of runs of the same frame over the whole text.
6. Near pair: two runs on one page, in different words, 2..8 word places apart, whose collapsed words differ by
   >= 3 Levenshtein edits over units (an e run is one unit).
7. r = (mean product over near pairs in the text as written, less the mean of that over within-page shuffles of
   word order) / (mean squared residual over all runs).
8. Shuffle mean, two ways. Exact: ratio of the exact expected sum of products to the exact expected pair count
   (a pair of words ends 2..8 apart with the chance the number of place pairs 2..8 apart is of all pairs on a
   page of n words). Large sample: 4000 random shuffles, the mean of the per-shuffle means. I report both and
   which I take for each check.
9. p: one-sided, 999 shuffles of my own, (1 + #null >= real)/1000.
10. Placebo: run i on page k and run j on the next page (file order of pages with paragraph text); the place of i
    less the place of j is 2..8, each page shuffled alone; edits >= 3. Same scale and same null method.
11. Second count: a direct loop over words, no arrays, no shared code with item 6, for the observed pair count and mean.

## Checks and bars (fixed now)

| id | check | pass |
|---|---|---|
| C1 | gap parse | no word joins across `<->` or `<~>`; list any naive-join case |
| C2 | e runs | equal to T854's 13,460 ZL and 13,450 IT2a, if its script gives them (read from COUNTS) |
| C3 | near pairs | exactly 30,814 ZL and 31,257 IT2a |
| C4 | mean residual product | within 1e-9 of score.json `mean` |
| C5 | r | differs from score.json by under 2 standard errors of T854's own 999-draw mean (sd / sqrt 999, about .00017), and equal to it at 4 decimals reported separately |
| C6 | placebo pairs and r | pairs exact (26,446 / 26,782); r within the same bar |
| C7 | p | my p <= .005 in both, or if not, report the figure; the verdict rule read from my numbers |
| C8 | second count | equals C3 and C4 |
| C9 | order of sets | my counts do not change under two PYTHONHASHSEED values |
| C10 | verdict rule | r >= .015, p <= .005, placebo r < r/2 in both readings, from my numbers |

Verdict: supported if every check passes; refuted if any fails with a concrete case; undecided if a check cannot run.
Anything done beyond this list is labeled exploratory.
