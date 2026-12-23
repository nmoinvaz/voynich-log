# T1556 plan: independent recount of T329 (strip the added margin glyph)

Written before any count. Sources used: results/t329.md, results/t327.md (the report), the T329, T327 and T156
rows, F326, and the T1405 recount's README only as a parse-option list. Not opened before counts are saved:
t329_strip_margin.py, any t327 script, their imports (incl. the loader they use).

## Hypothesis
T329's printed values follow from its stated rule when recomputed by someone who did not write it.

## Rule (own reading)
- Data: ZL3b-n.txt. Language per page from `$L` (A or B). Paragraph lines only (`P` locus type).
  A paragraph starts at `<%>`, a `*` locator, or after a paragraph end. Lines after the first are "openings".
- Glyph units: cth ckh cph cfh ch sh, then single letters.
- Vocabulary per language: words at word index >= 1 of any line (non-initial).
- Strip: opening word w is stripped if w is not in the non-initial vocabulary and w minus its first glyph
  (non-empty) is.
- Pair: (last glyph of the last word of line i, first glyph of the stripped remainder of line i+1).
  Whole-word variant: first glyph of the unstripped opening for the same pairs.
- Statistic: plug-in MI in bits over the pairs. Null: second element permuted within (paragraph,
  last-line flag of line i+1), no self pairs, z = (obs - mean)/sd.
- Planted: same number of mid-line word pairs (word i -> i+1, i+1 not initial), a glyph drawn from the stripped
  glyph tally prefixed to the second word; MI of last glyph of word i with the first glyph of the unprefixed
  second word; same null. Negatives: second word replaced by a random non-initial word of its paragraph before
  prefixing, 5 seeds each, 10 in all.
- Gates (T329 task row): planted z >= 3 in A and in B; negatives >= 3 at most 1 of 10. Combined z = (zA+zB)/sqrt2.

## Tolerances (fixed now)
| Value | Kind | Match rule |
|---|---|---|
| lines, openings (A 1323, B 1988), stripped pairs (244, 309), stripped glyph tallies | exact | last printed digit |
| z stripped / z whole (A, B) | draw-based (target 500 draws) | within 4*sqrt(SE_t^2+SE_o^2)+0.005; SE(z) = sqrt(1/(2*(n-1)) + z^2/(2*(n-1))) style estimate of the permutation-z error: SE ~ sqrt((1 + z^2/2)/n) with n = draws. Own run uses 20000 draws |
| planted A, B | draw-based (pair choice, glyph draw, 500 null draws) | SE_t = SE_o = SD of the planted z over 40 own seeds; tolerance 4*sqrt(2)*SD + 0.005 |
| negatives >= 3 count (0 of 10) | draw-based, at the floor | pooled rule: pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2) with own hits over 200 negatives (40 seeds x 5) rescaled to n = 10 draws per run |
| gates (A planted < 3 fail; B pass; negatives pass) | decided by one draw | judged by the planted SD above: the A gate is a match if own mean planted A + 4 SD reaches below/above 3 consistently with 2.47 under the tolerance; the call "control-failed" follows if the A planted fails the bar |
| combined z -0.60 | derived | from the two z values, +-0.01 beyond their tolerance |
| Hash-seed dependence | | all sets sorted; also run with PYTHONHASHSEED 0..4 and report spread |

## Deciding rows
Counts (openings, stripped, glyph tallies), z stripped A and B, z whole A and B, planted A and B, negatives
count, the gate outcomes, the verdict "control-failed" (A planted under 3).

## Loader
If the logged values reproduce only under an older loader (letters inside {...} deleted), judge under that
one and report the committed loader's values beside them. Unstated steps (brace, [a:b], comma, apostrophe,
gap marks, `@` and `?` words, paragraph starts, non-P loci, vocabulary scope, singleton-group permutation)
are listed in README.md with the option chosen and its effect.

## Verdict
supported: every deciding value matches and the gate outcomes and the call follow. refuted: one fails, with a
concrete case. undecided: a check cannot run.
