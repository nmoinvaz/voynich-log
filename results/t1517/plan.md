# T1517 plan: recount of T176

Written and committed before any count.

## Read before the blind pass

- Issue #1120 and T1517's row.
- results/t170_176.md (whole file), T176's row in tasks.csv, F178 in findings.csv.
- The docstring of scripts/t170_176.py. It names the tasks and the usage and states no rule.
- The opening part of the repository README.md, which summarizes other rounds and holds no T176 value.
- T1316's row in tasks.csv (tolerance wording only).

## Blind parse and count

These are the natural readings. The report and task row state none of them except where noted.

1. Input: dl/ivtff/ZL3b-n.txt. Page language and hand from `$L` and `$H`.
2. Loci: paragraph text only (locus type starting with P).
3. Comments `<!...>`, `<%>` and `<$>` are removed. `<->` is a space. `[a:b]` takes a.
4. Braces: letters inside `{...}` are kept (committed loader). A second run deletes them (old loader).
5. Words split at `.` and `,`. Apostrophes are removed. A word with `?` or `@nnn;` is unreadable,
   and a pair touching it is dropped.
6. Glyphs: ch, sh, cth, ckh, cph, cfh are one glyph each; every other letter is one glyph.
7. Pairs: adjacent words within one line. Symbol pair = (last glyph of left, first glyph of right).
8. MI: plug-in estimate in bits.
9. Shuffle: all words of a page are permuted and dealt back into the same line lengths.
10. Groups: (language, hand) with at least 5,000 pairs.
11. Equal size: n = the smallest group's pair count.
12. Draw (stated: 40 draws): pages of the group drawn with replacement until n pairs, cut to n pairs;
    excess = MI(real) - MI(shuffled once). The cut drops the same positions from both.
13. Value = mean of the 40 excesses. Range = 2.5 and 97.5 percentiles, linear interpolation.
14. Fixed seed 1. Output does not depend on set or dict order.

## Tolerances

- Exact (pair counts 8,970, draw count, group list): must match exactly.
- Mean excess: |T176 - own| <= 4 * sqrt(SE_t^2 + SE_o^2) + 0.0005.
  SE_o = sd(own excesses) / sqrt(40). SE_t = SE_o * sqrt(40 / n_t), n_t = draws T176's code ran.
- Range end: same form. SE_o = standard deviation of that percentile over 10,000 resamples
  (with replacement, seed 2) of the 40 own excesses. SE_t = SE_o * sqrt(40 / n_t).
- T176 values are compared as printed in results/t170_176.md, to 3 decimals.

## Deciding rows

- Pair count of A hand 1, B hand 2, B hand 3 (exact).
- Mean excess of the three groups.
- Lower and upper range end of the three groups.
- Call: the B hand 2 and B hand 3 ranges do not overlap (hand-specific).
- Call: both B values lie above A's with no range overlap (the large gap is A to B).

All other rows (F178's note that A has one hand with enough text, the draw count, the other
loader) are reported and do not decide.

## Decision

supported if every deciding row passes. refuted if one fails, with the concrete case.
undecided if a check cannot run. The verdict is judged under T176's code convention for every
step left unstated, read only after the blind pass is committed. The blind pass is reported
beside it. If T176's values need the old loader, it is judged under that loader and the
committed loader's values are reported too.
