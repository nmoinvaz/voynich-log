# T1389 plan: recount of T141

Written before any count. Read so far: the T141 section of results/t138_141.md, T141's row in
tasks.csv, F139 and T1389's row, plus the ZL3b-n.txt header and locus-type tally. No T141 code, log
or import. Python standard library only, one process, `nice -n 10`. The solver is not used.

## Data

`dl/ivtff/ZL3b-n.txt` (this sprite's `~/w992/dl`).

## Parse (blind pass, fixed before any count)

1. Keep loci whose type letter is P (P0, P1, Pb, Pc, Pr, Pt, any position code).
2. A page's language is `$L` in its page header. A is `$L=A`, B is `$L=B`; other pages are out.
3. `<%>` starts a paragraph; `<$>` ends it; a page end also ends it.
4. Line text: `<->` and `<~>` become a space, other `<...>` is dropped (so `<!@254;>` is dropped),
   `[x:y]` becomes x, `{...}` keeps its content, `@nnn;` is one private glyph. `.` `,` and space
   break words. An apostrophe is its own glyph.
5. Glyph units: cth, ckh, cph, cfh, ch, sh are one glyph each; every other character is one glyph,
   `?` included.
6. A line's last glyph is the last glyph of its last word. A line with no word is dropped before
   the 4-line count.
7. Units: paragraphs with 4 or more lines, per language.
8. Modal glyph of the other lines: the commonest last glyph among all lines but the final one.
   Ties go to the glyph met first. (Tie rule is unstated in T141; variants reported.)
9. Match: final line's last glyph equals the modal glyph. Rate = matches / units.
10. Re-pairing: shuffle the modal glyphs among the language's paragraphs (a uniform permutation,
    fixed points allowed), keep final glyphs, recompute the rate. 1,000 draws, Mersenne Twister
    seeded 1389 (A then B). Re-paired = mean of the 1,000 rates. Ratio = rate / re-paired.
    p = (1 + draws with rate >= observed) / 1001. Exact null mean sum_g F_g M_g / n^2 given too.
11. Loader: the committed reading keeps letters inside `{...}`. The variant that deletes them
    (the loader before T796) is run alongside. If only the variant reproduces T141's values, the
    verdict is judged under it and the committed values are reported beside it.

## Tolerances (target values from results/t138_141.md; chant row out of scope)

* Exact: units and match share (rounded to the printed digit); match count follows from units and
  share. Must be equal after rounding.
* Re-paired %: |target - mine| <= 4 * sqrt(SE_t^2 + SE_o^2) + 0.05 points. SE_o = sd of my 1,000
  rates / sqrt(1000); SE_t = SE_o (T141 used 1,000 draws, SE not reported).
* Ratio (printed to 2 digits): |target - mine| <= 4 * ratio * sqrt(SE_t^2 + SE_o^2) / mean + 0.005,
  with mean the re-paired rate.
* p (3 printed digits): |target - mine| <= 4 * sqrt(SE_t^2 + SE_o^2) + 0.0005, SE_o =
  sqrt(p(1-p)/1000) from my p, SE_t the same from T141's. At 0, 1 or the floor 1/1001 the pooled
  formula in T1389's rule applies instead.

## Deciding rows

A and B: units, match share, re-paired share, ratio, p (10 values). The call: A ratio < 1.3 or
p >= .01, and neither language both < 1.1, so "undecided" must follow from my numbers. All else
(tie variants, exact null mean, deletion variant) is diagnostic.

## Decision rule

supported if every deciding value matches and the call follows; refuted if one fails under the
reviewed reading, with a concrete case; undecided if a check cannot run.
