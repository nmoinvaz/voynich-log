# T1308 plan: recount of T330

Written before any count. Sources read so far: results/t330.md, T330's row in tasks.csv, finding
F339, issue #911, and the header and locus-type tally of ZL3b-n.txt. No T330 or T327 code or log.

## Data

`~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`.

## Parse (blind pass)

1. Keep loci whose type letter is P (P0, P1, Pb, Pc, Pr, Pt, any position code).
2. A page's language is `$L` in its header. A+B is the pages with `$L=A` or `$L=B`.
3. `<%>` or a locus position `@` or `*` starts a paragraph; `<$>` ends it; a page end also ends it.
4. Line text: `<->` and `<~>` become a space, other `<...>` is dropped, `[x:y]` becomes x,
   `{...}` keeps its content, `@nnn;` becomes one private glyph. `.` and `,` break words.
5. Glyphs: cth, ckh, cph, cfh, ch, sh are one glyph each; every other character is one glyph.
   `?` stays as a glyph.
6. The opening is the first word. A line with no word is dropped before pairing.
7. Pairs are adjacent lines of one paragraph. The first glyph is the first glyph of the opening.
8. Line class is "first line of its paragraph" or not.

## Statistics

* D: mean glyph Levenshtein distance over pairs with the same first glyph.
* W: identical openings among those pairs.
* G: pairs with the same first glyph and different openings.
* S: all pairs at distance exactly 1.
* D and W null: openings permuted within (page, first glyph, line class).
* G and S null: openings permuted within (page, line class).
* 2000 permutations. E is the null mean, O/E = observed / E, z = (observed - E) / sd
  (population sd). A and B are the same draws restricted to their pages.
* Plant: A+B pairs with the same first glyph and distance <= 2 are visited in random order. The
  second opening is swapped with a random line of the same page, first glyph and line class whose
  opening is at distance >= 3 from the opening above the second. No donor: skip. 100% visits all
  eligible pairs; 50% visits a random half. 20 plant seeds; the reported value is the mean.

## Tolerances

* Exact values (pair counts, observed counts, observed mean D): equal after rounding to the
  printed precision.
* z: |T330 - mine| <= 3 * sqrt((1 + z*g3 + z^2 (g4 - 1)/4) / N) + 0.05, where g3 and g4 are
  the skewness and kurtosis of my draws, N = 2000, and 0.05 is half the printed last digit.
* O/E: |T330 - mine| <= 3 * (O/E) * (sd/E) / sqrt(N) + 0.005.
* Planted values: the same, with the variance across my 20 plant seeds added in quadrature
  inside the factor 3. Planted counts and swap counts use 3 * that sd + 0.5.

## Deciding rows

A+B pairs, same-glyph count, D mean, D O/E and z; A and B D z; A+B W count, O/E and z;
A+B G O/E and z; A and B G O/E; the 100% plant D z.

Everything else in F339 and t330.md is diagnostic. The six T331 negative controls are not part of
the blind pass; they are compared after it, once the text source is read from the reviewed code.

## Decision rule (issue #911)

supported if every deciding value matches; refuted if one fails under the reviewed code's parse
convention, with a concrete case; undecided if a check cannot run.
