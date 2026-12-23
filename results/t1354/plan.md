# T1354 plan: independent recount of T182 (B hands 2 and 3)

Written before any word count. The page headers were read once to see the key syntax
(`<! $Q=.. $I=.. $L=.. $H=..>`); no page counts of hands or sections were recorded before this plan.
The reviewed script t177_183.py and its imports were not opened or run. No solver is used.

## Hypothesis
T182's values follow from its stated rule: over Currier-B pages of ZL3b (`$L=B`), hand 2 (`$H=2`, 46 pages)
against hand 3 (`$H=3`, 28 pages), the word-distribution JS divergence is .275, the null mean over 200 random
page splits of the same sizes is .215, p = .005; hand 2 sections H 20, B 19, T 4, C 3; hand 3 sections H 6, S 22.
Section = `$I`.

## Favors / refutes
- Favors: every deciding value below matches under the tolerances, and the call (p < .01, so "differ") follows.
- Refutes: a deciding value fails under the primary reading, with a concrete case (file:line in checks.csv).
- Undecided: a check cannot run.

## Own rule (primary convention, chosen now, from the report text alone)
- Pages: ZL3b-n.txt, header line `<fNN>  <! ...>`, keep `$L=B`; hand from `$H`, section from `$I`.
- Text: every locus line `<f..,..>` of the page (labels and ring text included). Comment lines (#) dropped.
- Tokens: delete `<...>` tags; `[a:b]` -> `a`; `{x}` -> `x`; split on `.` and `,`; drop empty tokens.
  Glyphs are not decomposed (a word is the whole transcribed string; `?` kept as written).
- Word distribution of a hand: pooled token counts over its pages, normalized.
- JS: Jensen-Shannon divergence in bits (log2, range 0..1) of the two pooled distributions.
- Null: shuffle the 74 pages, first 46 as group 1, last 28 as group 2, same JS. Draws: 200 with
  random.Random(1354) (the stated rule), and 20000 with random.Random(13540) for a tight null mean.
- p = (1 + #{null JS >= observed}) / (1 + draws).
- Sensitivity (exploratory, labeled as such): nats; paragraph lines only (`P*` loci); split on `.` only;
  `[a:b]` -> `b`.

## Tolerances (fixed now)
| Value | Target | Match rule |
|---|---|---|
| hand-2 pages, hand-3 pages | 46, 28 | exact |
| section counts (6 rows) | as above | exact |
| JS observed | 0.275 | equal after rounding to 3 digits (exact count-based value) |
| null mean | 0.215 | within 4*sqrt(SE_t^2+SE_o^2)+0.0005. SE_o = sd/sqrt(draws). SE_t not reported, so SE_o*sqrt(draws_own/200). Applied to the 20000-draw run: tol = 4*sqrt(sd^2/200 + sd^2/20000)+0.0005. For the 200-draw run: 4*sqrt(2)*sd/sqrt(200)+0.0005 |
| p | 0.005 | floor 1/201 matches floor. 200-draw run: p must be at floor (0.005 printed). 20000-draw run: p_hat within 4*sqrt(SE_t^2+SE_o^2)+0.0005 of 0.005, SE_t = sqrt(.005*.995/200), SE_o = sqrt(p_hat(1-p_hat)/20000) |
| call: p < .01 means "differ" | differ | follows if p printed < .01 |

Deciding rows: page counts (2), section counts (6), JS observed, null mean, p. The call follows if those hold.
The hand 2 vs hand 3 section confound (F184's own caveat) is not part of the claim and is not tested.

## Unstated steps (to be listed in README after reading the reviewed code)
Token separators, markup handling, label/ring lines, JS log base, pooling, p formula, null seed/draw order.
Counts are first written to counts_first.csv; the reviewed code is read only after that file exists.
