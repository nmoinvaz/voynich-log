# T1417 plan: recount of T072

Written before any count. Sources: results/t072.md, results/t071.md, the T071 and T072 task rows,
F067, issue 1020. The header of ZL3b-n.txt was inspected for its syntax.

## What is counted

For Currier A and B separately (page header `$L=`), from ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt:

* pairs of neighboring words joined by a clear space (`.`) or an uncertain space (`,`)
* n = the smaller of the two counts; both groups are compared at n pairs
* edge MI excess: plug-in mutual information (bits) between the last glyph of the left word and the
  first glyph of the right word, minus the same after shuffling the right words' first glyphs among
  the group's own pairs
* within-word MI: plug-in MI of adjacent glyphs over all words of the language
* R = edge MI excess / within-word MI, and the ratio uncertain R / clear R

## Parse steps (blind pass)

1. Take locus lines of type P (paragraph). Skip `#` comments.
2. Remove `<!...>` comments, `<%>` and `<$>`. A `<->` or `<~>` break ends the chain of pairs.
3. `[a:b]` reads as `a`. `{...}` is read two ways: `keep` (letters kept, braces dropped) and
   `delete` (braces and letters removed).
4. Drop apostrophes. `@nnn;` is one glyph.
5. Split on `.` and `,`, keeping the mark. A word that is empty or holds `?` ends the chain.
6. Pairs never cross a line.
7. Glyphs: `ch`, `sh`, `cth`, `ckh`, `cph`, `cfh` are one glyph each, else one character.

## Draws

D = 2000 draws per group, Python `random.Random`, fixed seeds. Each draw takes n pairs without
replacement (the whole group if it has n pairs) and one shuffle of it. The excess is the mean over
draws of MI(sample) - MI(shuffled sample). R divides it by the within-word MI.

## Tolerances

* Exact: pair counts (793 and 1,614, both groups of a language). No tolerance.
* Draw-based: the four excesses, four R values and two ratios. All depend on a random shuffle or
  sample. Tolerance = 4 * sqrt(SE_target^2 + SE_own^2) + half the last printed digit
  (0.0005 excess, 0.005 R, 0.05 ratio).
* SE_own of an excess: from the draws. vs = variance of MI(sample) over draws (0 when the group is
  the whole set), vp = variance of the excess minus vs (floored at 0).
  SE_own = sqrt((vs + vp) / D).
* SE_target of an excess: sqrt(vs / K + vp / (K * M)), with K subsamples (1 if K is not used for a
  whole group) and M shuffles per subsample as the reviewed code runs them. This is "own SE times
  sqrt(own draws / target draws)" applied to each source of draws.
* SE of R: SE of the excess / within-word MI. SE of a ratio u/c: ratio * sqrt((SE_u/u)^2 + (SE_c/c)^2).
* F067 ranges (2.6-4.2x, R 0.34-0.36, 0.08-0.14) use the tolerance of the row each end comes from.

## Deciding rows

Deciding: the two pair counts per language, four excesses, four R values, two ratios, F067's copies
of them, and the two calls (uncertain R >= 3 * clear R with >= 500 uncertain spaces: A meets it, B
does not).

Not deciding: F067's "B's clear spaces alone show R above every language" (checked against the
language rows of results/t071.md, not recounted), and T071's all-space values.

## Decision rule

`supported` if every deciding value matches and the call follows. `refuted` if one fails, with the
concrete case. `undecided` if a check cannot run. If the values match only with `{...}` deleted, the
verdict is judged under that loader and the `keep` values are reported beside them. Steps this plan
or the report leave unstated are judged under the reviewed code's convention, read only after the
blind counts are committed and pushed.
