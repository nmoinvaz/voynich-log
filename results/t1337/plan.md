# T1337 plan: recount of T357, written before any count

Sources read so far: issue #940, results/t357_ZL3b-n.md, results/t357_IT2a-n.md,
T357's row in tasks.csv, finding F353. Data: ~/Source/voynich-log/dl/ivtff
(ZL3b-n.txt and IT2a-n.txt; same bytes as the voynich_20261028/data copies named
in the reports). Nothing is read or decoded.

## Parse (blind reading)

1. Keep loci whose type starts with P. Page = folio tag.
2. A paragraph starts at `<%>` (or a new page) and ends at `<$>`. Vertical pairs
   never cross a paragraph or a page.
3. `<->` and `<~>` are drawing gaps and word breaks. `.` and `,` are word breaks.
   Other `<...>` comments are removed. `[a:b]` takes a. Braces are removed.
4. Glyphs: cth, ckh, cph, cfh, ch, sh are one glyph each, as is each `@nnn;`;
   every other character is one glyph. A word starting with `?` has no first
   glyph and its pairs are left out of glyph tests; a word containing `?` never
   counts as a whole-word match.
5. Position of a word = character column of its center in the cleaned line
   (glyphs joined by one column per break). Line width = its length.

## Pairs (lower word, upper word)

- Line openings: first word of line i with first word of line i-1.
- Post-gap openings: k-th word after a gap in line i with the k-th in line i-1.
- Straight above: each word of line i with the word of line i-1 whose center is
  nearest (ties: left one). d offsets: that word's index plus d; drop if outside.
- Same word index: word k with word k; drop if outside.
- Half a line right: nearest word to (center + width_above/2) mod width_above.
- Whole word: exact word equality. "One word right" = d=+1. "Two lines above"
  uses line i-2 of the same paragraph. "Other line": one line of the same page,
  not adjacent, of opposite parity, drawn at random per lower line; straight above
  by column.

## Null and statistics

- Cell = (stratum, class). Stratum = page; for the d rows, (page, fifth of the
  lower line), fifth = floor(5*center/width). Class = parity of the lower line's
  index on the page; two lines up: floor(index/2) mod 2; other line: lower
  parity.
- 1000 permutations of the lower words within each cell; matches summed over
  cells. O/E = observed / null mean, z = (observed - mean)/sd.
- MI z: mutual information between upper and lower first glyph, same pairs and
  null, z against the 1000 permuted values.
- Halves: pages shuffled with the seed (348 openings and post-gap, 355 first
  glyph, 356 whole word) and cut in two.

## Tolerances

- n: exact.
- z (and MI z): own SE = sqrt((1 + z^2/2)/1000).
- O/E: own SE = (O/E) * (null sd/null mean)/sqrt(1000).
- Target draws = 1000, as both reports and the task row state, so
  SE_target = own SE. Pass if |T357 - own| <= 4*sqrt(2)*own SE + half the last
  printed digit (0.005 for O/E, 0.05 for z in tables, 0.005 for MI z).
  F353's rounder figures use half their own last digit.
- "peak at d = 0 over 1.01-1.07 two words away" is checked as its three values.

## Deciding rows

Every manuscript value in F353, and n, O/E, z of every full-sample manuscript row
of the two reports (ZL3b and IT2a), and the four MI z. Half-sample values are
compared and listed but do not decide on their own. Latin and German rows are
out of scope.

## The call

Read from F353: line openings avoid the glyph above (z <= -3); the post-gap
avoidance is gone (|z| < 3); first glyph straight above repeats with d=0 the
largest of the five offsets and z >= 3; whole word on the line above is
over-repeated (z >= 3). The report's re-application of the T348, T355 and T356
rules is checked after the counts, when those rules may be read.

## Decision

supported if every deciding value matches under the reviewed code's conventions
and the call follows; refuted if one fails under that reading, with a concrete
case; undecided if a check cannot run. Steps the plan leaves unstated are first
read as above, then, after the blind pass is committed and pushed, taken from the
reviewed code and listed in unstated.csv.
