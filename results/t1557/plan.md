# T1557 plan: independent recount of T343

Written before any count. Sources read: results/t343.md, the two T328 report blocks (results/t328*),
the T328 and T343 rows of tasks.csv, F343 in findings.csv, issue #1160. No T343 or T328 script or log
has been opened. Data: the IVTFF files `ZL3b-n.txt` and `IT2a-n.txt` in `~/Source/voynich-log/dl/ivtff`.

Runner: the coordinator assigned this to the Mac mini (python3.14 -I -B, nice -n 10, one process),
not surface-laptop-4 as the issue body says.

## What is counted

For ZL3b and IT2a: the number of post-gap pairs and their pages; first-glyph MI z; same-first-glyph
O/E and z; the margin reference (5th percentile and median of MI z, median O/E and same-glyph z); the
same-position reference (median and 95th percentile of MI z, median O/E and same-glyph z); the control
outcome and the call.

## Parse steps

Steps marked (U) are not stated by the sources. They are my guess and are checked against the
reviewed code only after the first counts are pushed.

1. Keep lines whose locus type is P (any of @P0, +P0, *P0, =Pt and so on). Page = folio id.
2. A paragraph runs from `<%>` to `<$>`. Consecutive lines means adjacent lines of one paragraph.
3. (U) Remove `<!...>` comments. `[a:b]` gives the first reading. `<~>` is a plain word break.
4. (U) `{...}`: run both loaders. "kept" keeps the letters (the current convention); "deleted" drops
   them (the convention before T796). Drop apostrophes.
5. (U) `.` and `,` both separate words. A word with any character outside a-z (`?`, `@nnn;`) is dropped.
6. `<->` is the gap. (U) A line is split if at least one kept word stands before its first gap and one
   after it. The post-gap word is the first kept word after the first gap.
7. (U) Glyph = EVA character, except that ch, sh, cth, ckh, cph, cfh are one glyph each.
8. Pair = (upper first glyph, lower first glyph) of the post-gap words of two consecutive split lines.
9. MI is the plug-in estimate. z = (observed - mean) / sd over 200 permutations of the lower glyph
   within page. (U) Population sd.
10. Same glyph: O = pairs with equal glyphs. (U) E = mean O over the same permutations, z likewise.
    The closed-form E is reported beside it.
11. (U) Margin sample: for each page with n post-gap pairs, draw n pairs of first words of consecutive
    paragraph lines (split or not) on that page, without replacement, with replacement only if the page
    has fewer than n. 200 samples, each scored with 200 permutations.
12. (U) Same-position sample: for each post-gap pair with word indices (i, j), draw, with replacement,
    a pair of consecutive unsplit lines on the same page that have words i and j. A pair with no
    candidate is skipped. 200 samples, each scored with 200 permutations.
13. (U) Percentile q of 200 values = sorted[int(q*200)]; median = mean of the two middle values.

Seeds are fixed. No result depends on set or dict order (all draws come from lists in file order).

## Tolerances

- Exact (match to the last printed digit): pair and page counts. O/E too, but only if the reviewed code
  computes E in closed form.
- Draw-based: |T343 - mine| <= 4*sqrt(SE_t^2 + SE_o^2) + half the last printed digit
  (0.005 for two decimals, 0.05 for one).
  - Post-gap z, same-glyph z and O/E: SE_o = sd of the statistic over 100 independent runs of
    200 permutations each. SE_t = SE_o*sqrt(200/B_t), B_t = the draw count T343's code ran (200 until read).
  - Reference medians and percentiles: SE_o = bootstrap sd (2000 resamples) of the quantile over my 200
    sample values. SE_t = SE_o*sqrt(200/n_t), n_t = 200 samples.
  - If a p or share sits at 0 or 1 or at its floor, the pooled rule of the issue applies (none is
    expected here).
- Control gate: the outcome matches if mine equals T343's. If it differs, it still matches when the
  deciding margin (margin 5th pct - same-position 95th pct, or margin median - 3) differs from T343's by
  no more than 4 SE plus the printed half digits.

## Deciding rows

All numbers in results/t343.md and in F343 (ZL and IT2a), plus the two control outcomes and the two
calls (ZL control-failed; IT2a undecided). The post-gap, margin and same-position rows of both
transcriptions all decide.

## Decision rule

supported if every deciding value matches and the gate outcomes and calls follow; refuted if one fails,
with a concrete case; undecided if a check cannot run. If the logged values reproduce only with the
loader as it ran when T343 was logged, judge under that loader and report the current loader beside it.
