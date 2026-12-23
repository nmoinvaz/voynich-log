# T1386 plan: recount of T173

Written before any count. Sources read: issue #989, the T173 section of results/t170_176.md, T173's row in tasks.csv, F175 in findings.csv. The same file view also showed the T174 to T176 sections, which are not used.

## Parse steps (blind reading)

1. Read dl/ivtff/ZL3b-n.txt. Skip lines starting with `#`.
2. A page belongs to A or B by `$L=` in its header.
3. Take every locus of the page (paragraph, label, circle, radius) in file order.
4. `<->` and `<~>` break words. Other `<...>` marks are removed.
5. `[x:y]` takes the first reading. Braces are removed and their letters kept. Apostrophes are removed.
6. Split at `.`, `,` and white space. Drop any word with a character outside a-z (`?`, `@nnn;`).
7. A glyph is cth, ckh, cph, cfh, ch, sh or one other letter.

## Counts

- Pairs: words i and i+d of one page, across lines, d = 1..20, pooled over the pages of a language.
- Near: glyph edit distance 0 or 1.
- Shuffle: permute the words of each page; 20 draws; Python `random.Random(1386)`.
- Excess(d) = observed share / mean of the 20 shuffled shares - 1.
- Mean 1-3 and mean 10-20 average the excess over d = 1, 2, 3 and d = 10..20. Ratio = mean 1-3 / mean 10-20, printed `inf` when mean 10-20 <= 0.

## Tolerances

Every logged number is draw-based; the report prints no observed count.

- SE_own: delete-one jackknife over the 20 draws, for each statistic.
- SE_target = SE_own * sqrt(20 / 20).
- Tolerance = 4 * sqrt(SE_target^2 + SE_own^2) + half the last printed digit (0.005 for a whole percent, 0.05 for a one-decimal ratio, half the 17th digit for the printed dictionary).
- A printed `inf` says mean 10-20 <= 0. It matches if the recount's mean 10-20 is no more than 4 * sqrt(2) * SE_own above 0. Whether the recount also prints `inf` is reported beside it.
- No p value or share at 0 or 1 is logged, so the pooled-SE rule has no case.

## Deciding rows

- Deciding: every Voynich A and Voynich B number in the report table, the report's printed dictionary and F175, plus the call for A.
- The call: copy-like decay if mean 1-3 >= 2 * mean 10-20 and mean 1-3 > 0.
- Not deciding: B's call under the same rule (the issue does not state one); Naibbe and Latin rows (the issue asks for A and B; their texts are not named, so they are counted only after the blind pass, if the inputs can be found).
- Timm rows are out of scope and taken as printed.

## Decision

Supported if every deciding value matches and the call follows. Refuted if one fails under the reviewed code's convention, with the case named. Undecided if a deciding check cannot run. If the logged values need the loader as it ran when logged, judge under it and print the committed loader's values beside them.
