# T1365 plan: recount of T169 and T170

Written before any count. Sources read: the T169 section of results/t162_169.md (lines 80 to 88),
the T170 section of results/t170_176.md (lines 1 to 10), the task rows of T169 and T170, F171, F172
and issue #968. Python standard library (3.14, -I -B), one process at nice 10.

## What is counted

For Currier A and B: line-final and mid-line word counts, mean glyphs of each, shortening
(1 - final mean / mid mean) and its 95% bootstrap interval. For B also the same after removing
line-final and mid-line words ending in m or g, and the last-glyph shares of line-final and mid-line
words (y, m, l, n, r, s). The Latin control is taken as printed (-0.8%).

## Parse steps (first pass)

Stated: ZL3b, Currier A and B, paragraph-final lines excluded, ending = last glyph.
Unstated, natural reading taken:

1. File dl/ivtff/ZL3b-n.txt. Language from the page header $L. Pages without $L are left out.
2. Only paragraph loci (locus type beginning with P).
3. A paragraph-final line is one carrying <$>. It is dropped whole.
4. Remove inline comments and <%>, <$>. The drawing break <-> and <~> split words.
5. [x:y] takes x. Braces are removed. Apostrophes are removed. Letters are lowercased.
6. "." and "," split words.
7. Glyphs: ch, sh, cth, ckh, cph, cfh and each @nnn; code count one; any other character counts one.
8. Line-final is the last word of a line. Mid-line is every word that is neither first nor last.
   A one-word line gives a line-final word only.
9. Words containing "?" are dropped after positions are set.
10. Bootstrap: resample words with replacement, final and mid groups separately, 2,000 draws,
    percentile bounds at 2.5% and 97.5%, fixed seed 1365.

After the blind pass is committed, the reviewed code is read and its convention is used for judging.

## Tolerances

- Counts: exact.
- Means: round to the printed 2 decimals and match.
- Shortening and shares: round to the printed 0.1 point and match.
- Unrounded point shortenings printed in the two reports: within 1e-12.
- Bootstrap bounds (printed or unrounded): within 4*sqrt(SE_target^2 + SE_own^2) plus half the last
  printed digit. SE_own is half the distance between the own-draw quantiles at p - s and p + s,
  s = sqrt(p(1-p)/own draws). SE_target = SE_own*sqrt(own draws / target draws), with target draws
  from the reviewed code.

## Deciding rows and rule

Deciding: every value named in the issue (A and B counts, means, shortening, interval bounds; B
count and shortening without m/g words; the twelve last-glyph shares), the matching figures in F171
and F172, and the unrounded values in the two report sections. Latin figures are not checked. T168
values in the printed dictionary are out of scope.

T170 call: "endings explain it" if B shortening without m/g words is below 2%, "general" if it is
at least 5%; T170 is refuted (as a hypothesis) when general. T169 call: B exceeds the printed control
by at least 5 points with bootstrap p < 0.01 (share of draws with shortening <= -0.0084), A does not.

supported: every deciding value matches and the T170 call follows. refuted: one deciding value fails
under the reviewed code's convention, with the concrete case. undecided: a check cannot run.
