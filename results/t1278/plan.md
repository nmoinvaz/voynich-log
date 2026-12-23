# T1278 plan: independent recount of T380 (line-break reset without positional forms)

Written before any pair was built or counted. Inputs read so far: results/t380/t380_ZL3b-n.md,
t380_IT2a-n.md, the F389 row, the T380/T328 rows of tasks.csv (T328's row is the only source of the
"T328 method"), the ZL3b-n.txt and IT2a-n.txt headers and a few lines. Not opened: scripts/t380*,
results/t380/zl.log, it.log. Python standard library only, one process per run.

## Hypothesis

T380's numbers follow from its stated rule when rebuilt by a second runner. Stated rule: junction z
(T328 method, 200 permutations within page) across line breaks and plant stems; "unmarked" keeps pairs
whose left glyph is not m and right glyph not d, s, t, y; same-page in-line pairs with the same
restriction, matched in size, 100 samples; 5th percentile and median of their z.

Favors it: my counts equal T380's and my z and percentiles fall inside the tolerances below, so the
line-break and stem z sit near 0 while size-matched in-line z is far above.
Refutes it: a deciding count differs, or a deciding draw-based value lies outside tolerance (the case
is written down as file:line).
Alternative reading (strongest): the numbers depend on an unstated sampling or parse choice and move
under another reasonable choice. That is reported as a plan defect, not a failing check.

## Pair rebuild (my conventions, fixed now; each is an unstated step, listed in README.md)

Source: ZL3b-n.txt and IT2a-n.txt, pages with $L=A (A) or $L=B (B); A+B is the union.
Lines: loci whose type starts with P (@P0 +P0 *P0 =P0 =Pt +Pb @Pb +P1 ...), not labels or ring text.
Words: strip `<...>` tags except `<->` / `<~>` (gap marks), remove apostrophes, `{...}` keeps its
content, `[x:y]` keeps x, `@NNN;` and `?` make the word unreadable. Words split on `.`. Comma: first
try as a word space (ZL's uncertain space); alternative is a join; the one that reproduces T380's
counts is used and listed.
Glyphs: cth ckh cph cfh ch sh are single glyphs; every other character is one glyph.
- line break pair: last word of a line, first word of the next line on the same page, same paragraph
  (a line ending in `<$>` closes its paragraph). Left glyph = last glyph of the left word, right
  glyph = first glyph of the right word. Pairs with an unreadable word are dropped.
- plant stem pair: the word before and the word after `<->` (and `<~>` if the counts need it) in one line.
- in-line pair: two consecutive words in one line, separated by `.` (or a comma if comma is a space),
  not across a gap mark.
- unmarked: left glyph != m and right glyph not in {d, s, t, y}.
Junction z: plug-in MI(left glyph, right glyph) of the pair set. Null: right glyph permuted within page
(pairs of one page; the pair set is the restricted one). z = (MI - mean) / sd of 200 permutations.
Size-matched in-line reference: n pairs sampled without replacement uniformly from the in-line pairs
(with the same restriction) of the pages that hold the row's pairs; 100 samples as stated; each gets
its own z with 200 permutations. Percentile: linear interpolation (5th and 50th).

## Draws, tolerances (fixed before any count)

- Counts: exact.
- z of a row: I compute it from 4000 permutations (my value). T380 reports one 200-permutation
  draw. SE200 = SD of z over 40 independent 200-permutation batches of the same pairs. Match if
  |T380 z - my z| <= 3 * SE200 + 0.05 (0.05 is the printed rounding).
- In-line 5th percentile and median: 300 samples (3 groups of 100) per row. SE100 = SD of the statistic
  across 100-sample groups drawn with replacement from my 300 z values (2000 bootstrap groups of 100).
  Match if |T380 value - my 300-sample value| <= 3 * SE100 * sqrt(1 + 1/3) + 0.05.
- Seeds are fixed strings, so two runs are byte-identical. Comparison tables carry no timestamps.

## Deciding rows (verdict rests on these; all others are descriptive and are still listed)

ZL3b: A+B all line break (n 3311, z -1.5, 35.8/41.3); A+B unmarked line break (n 1302, z -1.2,
16.9/20.6); A+B unmarked plant stem (n 419, z 0.5, 4.2/6.4); A unmarked line break (n 614, z 0.6);
B unmarked line break (n 688, z -1.1). IT2a: A+B unmarked line break (n 1281, z -0.9, 15.4/18.0).
Counts of all 32 table rows are also compared (reported; only the deciding rows decide).
Also decisive: the T380 verdict rule applied to my ZL A+B unmarked line-break numbers
(refuted if z < 2 and matched in-line median >= 4).

Verdict: supported if every deciding value matches; refuted if one fails under that reading;
undecided if a check cannot run. Judged under the reviewed code's conventions where they differ from
mine (the code is read only after my blind counts are saved with their sha256 in stage_log.md).

## Controls (run first, kept even on failure)

1. Planted junction: line-break pairs keep their left glyph; each right glyph is drawn from the
   in-line distribution of right glyphs given the left glyph. Control passes if the unmarked planted z
   reaches my size-matched in-line 5th percentile (so the pipeline can see a junction at this n).
2. Null: right glyphs permuted over all line-break pairs, 20 draws; passes if mean z within +-1 and
   SD of z within 0.7 to 1.4.
If either fails the Voynich rows are not scored.

Not rebuilt: the Latin pour rows (the plan gives no pour recipe; they need the reviewed code).
Left out as outside "rebuild the Voynich pairs": nothing else.

## Addendum (stage 2), written after reading scripts/t380_reset_without_forms.py and scripts/t328_gap_junction.py, before any z or percentile was computed

Blind counts (results/t1278/blind_counts.csv, sha256 in stage_log.md) differed from T380's printed n by
-4 to +4 in 14 of 24 pair-count cells. The plan leaves these steps unstated; the reviewed code's convention
is adopted and judged (listed in README.md):
- a word that is not `[a-z]+` after markup removal (apostrophe, `?`, `@` char, digits) is dropped from its
  line, so its neighbors become adjacent; I had dropped the pair instead;
- tag removal, `[x:y]` -> x, `{..}` content kept, commas = spaces, `<->` = gap; `<~>` is deleted like any tag;
- paragraph start = `<%>` or locus `@`; paragraph end = `<$>`; a line break pair needs both lines kept,
  on one page, the next not a paragraph start;
- null for z: right glyph permuted within (page, right word is last in its line); for a line-break pair the
  flag is "next line has one word";
- size matching: per (page, right-last flag) counts of the row's pairs, pool pairs from the same stratum
  (without replacement while enough, else with; other flag if the stratum is empty);
- in-line pool for stems and breaks = "space" pairs (not across a gap) on the pages the row's pairs sit on,
  same restriction;
- percentile = sorted(v)[int(q * len(v))] (5th = 6th smallest of 100), median = statistics.median;
- z = (obs MI - mean null MI) / population SD of null MI (200 draws in T380).
The tolerances above stand. My percentile value is the mean of the statistic over my 3 groups of 100, using
this definition. My z is from 4000 permutations. Counts are compared after this change; the blind counts stay
on file as a first-pass result and as a list of plan defects.
