# T1283 plan: recount of T328 (finding F337)

Written before any count. Sources read: issue 886, T328's row in tasks.csv, F337 in findings.csv,
and the character and locus-type inventory of the IVTFF files (no pair counts).
T328's scripts, results/t328.md and every other T328 or T327 output stay closed until the blind
counts are committed and pushed.

## Data
dl/ivtff/ZL3b-n.txt and dl/ivtff/IT2a-n.txt.

## Steps
1. Keep pages whose header has $L=A or $L=B. Pool them.
2. Keep paragraph loci: locus type starting with P. A paragraph runs from a line holding <%> to a
   line holding <$>, within one page. Other locus types are skipped and do not break a paragraph.
3. In each line: <-> marks a drawing gap. <~> is neither a space nor a gap (no pair across it).
   All other <...> tags are dropped. [a:b] takes a. Braces and apostrophes are dropped.
   @nnn; is one glyph. "." and "," both separate words.
4. Glyphs: ch, sh, cth, ckh, cph, cfh are one glyph each; every other character is one glyph.
5. A pair is (last glyph of the left word, first glyph of the right word). A pair with "?" as
   either of those two glyphs is dropped.
   gap: adjacent words of one line with <-> between them.
   space: adjacent words of one line with no <-> or <~> between them.
   break: last word of a line and first word of the next line of the same paragraph.
6. Right-last flag: the right word is the last word of its line.
7. Junction z = (MI - mean) / sd (sample sd) over 200 shuffles of the right glyphs within
   (page, right-last flag).
8. References: for each gap pair's (page, flag) cell, draw as many space (break) pairs from that
   cell without replacement; if the cell holds fewer, take all of them. 200 samples each, every
   sample scored with its own z (200 shuffles). Percentiles by linear interpolation.
9. Same-glyph O/E = share of pairs with left == right, over sum_g p_left(g) p_right(g). For gaps:
   the gap pairs. For in-line spaces: all space pairs on pages that hold a gap pair.
10. Random generator: Python random.Random with fixed string seeds.

## Tolerances
- Counts, pages, O/E: exact at the printed decimals.
- Verdicts and the control pass: exact.
- Draw-based values (z, percentiles, medians): pass if the interval printed value +/- half a unit
  of its last printed digit meets [recount - 3 SE, recount + 3 SE]. SE is the Monte Carlo standard
  error of that value from my own draws: 2000 bootstrap resamples of the 200 shuffle values (for a
  z) or of the 200 sample z values (for a percentile or median).
  The 3 SE bound allows for my noise only, not T328's too, so it is strict.

## Deciding rows
ZL: gap pairs 732, A 518, B 214, pages 106, z 1.31, same O/E .98, space 5th pct (6.6, 6.57),
space median 9.1, break median 2.0, break 95th pct (3.4, 3.36), space O/E .54, control pass,
rule verdict refuted.
IT2a: gap pairs 769, z 1.18, same O/E .93, space 5th pct (6.1, 6.09), space median 8.7,
break median 1.2, break 95th pct (2.9, 2.86), control pass.
Not deciding: the 50-shuffle smoke values in the rule and caveats (no command was kept).

## Decision
supported if every deciding value matches under the reviewed code's convention for unstated steps;
refuted if one fails under that reading, with a concrete case; undecided if a check cannot run.
