# T1403 plan: recount of T127 and T128

Written before any count.

## Inputs
- ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt.
- Read so far: issue #1006, the T127 and T128 report sections, their task rows, F124 and F125.
- Own parser, Python standard library. No reviewed code is opened before the first pass is pushed.

## Parse
1. Page header `<f..>` with `$L=A` or `$L=B` sets the language. Pages without `$L` are skipped.
2. Lines: paragraph loci only (locus type starts with `P`), in file order.
3. Drop `<!...>` comments, `<%>` and `<$>`. `<->` and other inline tags become a word break.
4. `[a:b]` keeps the first reading. `{...}` keeps its letters (braces removed).
5. Words split on `.` and `,`. A word is kept only if it is all `a-z` after steps 3 and 4.
   Words with `?`, `@nnn;` or `'` are dropped. A line with no word left is dropped.
6. Glyph units: cth, ckh, cph, cfh, ch, sh, else one letter.

## Counts, for A and B
- Pairs: consecutive kept lines of the same page, across paragraph breaks.
- T127: share of pairs with equal first glyph.
- T128 m1: last glyph of line i equals first glyph of line i+1.
- T128 m2: first glyph of the last word of line i equals first glyph of line i+1.
- Shuffle: 200 draws, each permuting the line order inside every page. Seed 1403, one
  generator per language. All three measures are read from the same draws.
- Shuffled = mean share over draws. Ratio = real / shuffled.
  p = (1 + draws with share >= real) / 201.

## Calls (task rows)
- T127: clef-like if A or B >= 1.3x with p < 0.01; refuted if both < 1.1x; else undecided.
- T128: custos-like if any of the four measures >= 1.5x with p < 0.01; refuted if all four
  < 1.1x; else undecided.

## Tolerances
n = draws (200 here; the target's count is taken from its code once read).
| Value | Tolerance |
|---|---|
| Real share (6 values) | exact to the printed digit (0.1 point) |
| Shuffled share | 4*sqrt(SE_t^2 + SE_o^2) + 0.05 point; SE_o = sd of draw shares / sqrt(n_o); SE_t = SE_o*sqrt(n_o/n_t) |
| Ratio | same form with SE_o = real/shuffled^2 * SE of shuffled share, + 0.005 |
| p | 4*sqrt(SE_t^2 + SE_o^2) + 0.0005; SE = sqrt(p(1-p)/n) |
| p at 0, 1 or 1/(n+1) in either run | SE = sqrt(pbar(1-pbar)/n), pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2) |

A p the findings print with fewer digits is judged at the report's three digits.

## Deciding rows
- Deciding: every value in the two report tables (6 real, 6 shuffled, 6 ratio, 6 p), and the
  two calls. The F124 and F125 numbers repeat these.
- Not deciding: the later brace-kept values quoted in the F124 and F125 caveats.

## Decision rule (issue)
supported if every deciding value matches and both calls follow; refuted if one fails under
the judged reading, with a concrete case; undecided if a check cannot run. If the values
reproduce only with the loader as it ran when logged (letters inside `{...}` deleted), judge
under it and report the committed loader's values beside them. Unstated steps take the
reviewed code's convention once read, and are listed in unstated.csv.
