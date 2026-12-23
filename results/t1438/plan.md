# T1438 plan: recount of T044 and T050

Written before any count. Inputs read: results/t044.md, results/t050.md, the T044 and T050
rows of tasks.csv, findings F044 and F045, the issue body. No T044 or T050 script or import
has been opened.

## What is counted

- T044: 5 same-language Bible pairs, 2 Voynich same-language pairs, 10 cross-language pairs,
  the A vs B mean and range, the control outcome.
- T050: the same same-language pairs, 10 cross pairs on different passages, A vs B, the
  same-language maximum, the cross minimum, the control outcome.
- F044 and F045: the rounded values.

## Parse steps of the blind pass

1. Bible: dl/bible/{Latin,Italian,Finnish,German,Vietnamese}.xml. Text of every `seg`
   element in file order, lowercased. A word is a maximal run of letters and combining marks.
   Keep the first 60,000 words.
2. Halves: half 1 is words 0 to 5,500; half 2 is words 30,000 to 35,500.
3. Voynich: dl/ivtff/ZL3b-n.txt. Paragraph loci only, split by page variable $L (A or B).
   Drop `<...>` tags, take the first reading of `[x:y]`, split on `.`, `,` and `<->`, drop
   words holding `?`. Two loaders: letters inside `{...}` deleted (logged) and kept
   (committed). Half 1 is words 0 to 5,500; half 2 is words 5,500 to 11,000.
4. Network: the 100 most frequent words of a sample, ties by first occurrence. Each word's
   context vector counts its left neighbors and right neighbors among those 100 (200
   entries). Edge weight is the cosine of two vectors. No self edges.
5. Spectrum: eigenvalues of the normalized Laplacian I - D^-1/2 W D^-1/2, sorted.
6. Distance: mean absolute difference of the two sorted spectra.
7. T044 cross pairs: half 1 of one language against half 1 of the other. T050 cross pairs:
   half 1 of the first-named language against half 2 of the second.
8. A vs B: the 4 pairs of A halves against B halves; mean, minimum, maximum.

## Tolerances

- Distances, A vs B mean and range: rounded to 4 decimals, must equal the report exactly.
- F044 and F045 values: rounded to the digits printed, must equal exactly.
- Control outcomes and verdict words: must be equal.
- If the reviewed code draws at random, each draw-based value instead matches within
  4 * sqrt(SE_target^2 + SE_own^2) plus half the last printed digit, with
  SE_target = SE_own * sqrt(own draws / target draws) when not reported. For a p or share at
  0, 1 or 1/(draws+1) in either run, both SEs are sqrt(pbar(1-pbar)/n) with
  pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).

## Deciding rows

Every distance in the two report tables, the A vs B range, every number in F044 and F045, and
both control outcomes. The Voynich rows are judged under the logged loader ({...} letters
deleted) if it is needed to reproduce them; committed-loader values are reported beside them.

## Decision rule (from the issue)

supported: every deciding value matches and the control outcomes and calls follow.
refuted: one fails under the reviewed code's convention, shown with a concrete case.
undecided: a check cannot run.

Steps left unstated by the reports and rows are settled after the blind counts are pushed, by
reading the reviewed code. Each goes in unstated.csv and the code's convention is judged.
