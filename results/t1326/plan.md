# T1326 plan: recount of T332 (issue #929)

Written before any count. Sources read: results/t332.md, T332's tasks.csv row, finding F356, issue #929.

## Data and parse (ZL3b, dl/ivtff/ZL3b-n.txt)

1. Page language is `$L` in the page header. Pages without `$L=A` or `$L=B` are left out.
2. Keep every locus whose type starts with `P`. A paragraph runs from `<%>` to `<$>`.
3. Remove `<!...>` comments, `<%>`, `<$>`. `<->` and `<~>` break words. `[x:y]` reads as x. `{x}` reads as x. Apostrophes are dropped. `@nnn;` and `?` mark an unreadable sign.
4. Words split on `.`, `,` and space. A word holding anything but a-z is dropped and the gap closed.
5. Glyphs: greedy `cth ckh cph cfh ch sh`, otherwise one letter.
6. An opening is a line that follows another line of the same paragraph, both with a word left. There should be 3,311.
7. Mid-line vocabulary is kept per language: words at neither end of a paragraph line.
8. An opening is kept if its first word has two or more glyphs, is not in the mid-line vocabulary, and the word without its first glyph is. There should be 553.

## Statistics

* Plug-in mutual information between the last glyph of line i's last word and the second glyph of line i+1's first word (stripped), or its first glyph (whole word). Both use the same kept pairs, A and B pooled.
* Null: openings are permuted within (language, paragraph, whether line i+1 is the paragraph's last line). A permutation with any pair left in place is redrawn. A stratum of one pair stays as it is.
* z = (observed - null mean) / null standard deviation. O/E = observed / null mean, not compared.
* 5,000 permutations, `random.Random(1326)`.

## Tolerances

Pair counts (553, 3,311) match exactly.

z is draw-based. It matches if |T332 - own| <= 4 * sqrt(SE_t^2 + SE_o^2) + 0.005.
SE_o = sqrt((1 + z^2 / 2) / 5000), from own z. SE_t = SE_o * sqrt(5000 / 500).

A second, non-deciding column records |T332 - own| <= 3 * SE_o, the tighter wording of the run brief.
The issue's fixed rule decides.

## Deciding rows

* 553 kept pairs and 3,311 openings.
* z stripped (-0.59) and z whole word (-0.39).
* The call: own stripped z < 3, so refuted.

The planted and negative controls are out of scope and are not run.

## Verdict

supported if every deciding value matches and the call follows.
refuted if one fails under the reviewed code's convention, with a concrete case.
undecided if a check cannot run.

A step T332 leaves unstated takes the reviewed code's convention. That code is opened only after the first pass is pushed.
