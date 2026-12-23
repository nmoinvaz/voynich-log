# T1311: recount of T294, plan (written before any count)

## Read so far

Issue #914, the T294 row of tasks.csv, results/t294.md and F296. The IVTFF page headers, locus
types and a few lines of ZL3b-n.txt. The issue body also reports from T1280 (F1379) that the foot
pool is unstated (windows only 18/225, with labels 23/225). No t293 or t294 script or other output
has been opened. results/t294.md prints the 17 quire feet and openings and F296 gives 4,457 random
pairs, so the parse below is not blind to those printed values.

## What is counted (ZL3b-n.txt)

1. Pages are the `<fNNN>` headers in file order. The quire is `$Q`.
2. Loci are kept by the type letter after the position mark: P is paragraph text, L is a label.
3. Cleaning, in order: drop `<!...>`, `<%>`, `<$>`; `<->` and `<~>` become a space; `[a:b]` takes
   the first branch; braces are removed and their letters kept; `@NNN;` becomes one placeholder
   letter `*`; apostrophes are dropped. `?` stays as a letter.
4. Words are split at `.`, `,` and spaces.
5. Foot: the last 3 words of the page's last P line, plus every word of every L locus.
6. Opening: the first 3 words of the page's P text, running on to later lines if needed.
7. The 3-word cut comes first, then only words of 4 or more EVA characters are matched.
8. A pair matches exactly if any foot word equals any opening word. It matches within one edit if
   any two have Levenshtein distance 0 or 1. A pair counts once.
9. Next-page pairs: each page and the one after it. Quire pairs: the last page of each quire and
   the first page of the next quire present.
10. Random pairs: for each page that has a next page, draw 20 pages uniformly from all pages and
    drop draws equal to the page or its successor. Seed 1311. Spread comes from 2,000 further draw
    sets, seeds 0 to 1999.

## Tolerances

* Exact values (pair counts, match counts, printed words): equal.
* Rates of exact counts: equal at one decimal.
* Draw-based values (random pair count, matches, rates): T294's value within 3 standard deviations
  of the mean over the 2,000 draw sets. The standard deviation is the Monte Carlo standard error
  of one draw set. Rates are compared at T294's printed rounding (half a unit added).

## Deciding rows

page->next: pairs 225, exact 5, one-edit 25, rates 2.2% and 11.1%. Quire: pairs 17, exact 0,
one-edit 0. Random: pairs 4,457, exact 45, one-edit 286, rates 1.0% and 6.4%.

Not deciding: the printed foot and opening words of the 17 quire pairs, and F296's wording.
Numbers in F296's notes that come from later tasks (T785, T822, T828, T866) are not T294's and are
not recounted.

## Decision rule

From the issue: supported if every deciding value matches; refuted if one fails under the reviewed
code's convention, with a concrete case; undecided if a check cannot run. Where a step above turns
out to differ from the reviewed code, the difference goes to unstated.csv and the numbers are
judged under the code's convention. The blind pass is kept.
