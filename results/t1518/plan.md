# T1518 plan: recount of T187

Written before any count.

## Inputs read

- results/t184_192.md, results/t162_169.md.
- The T169 and T187 rows of tasks.csv and finding F189.
- Issue #1121.
- The top docstrings of scripts/t184_192.py and scripts/t162_169.py, stopping at the
  closing quotes. Neither states the rule. No other code.

## What is counted

For hand 2 and hand 3 separately: lines used, line-final words and their mean glyph count,
mid-line words and their mean glyph count, shortening = 1 - mean(final) / mean(mid), and a
200-draw bootstrap 95% range.

## Parse steps (natural reading of unstated points)

1. dl/ivtff/ZL3b-n.txt.
2. A page belongs to a hand by `$H=` in its page header. All sections and languages.
3. Keep paragraph loci only (locus type P). Labels, circles and radial text are left out.
4. Drop paragraph-final lines: those holding `<$>`.
5. Remove `<...>` tags and comments. `[a:b]` takes the first reading. Keep the letters
   inside `{...}` (current loader). `@nnn;` is one unknown glyph.
6. Split words at `.` and `,`, and at drawing breaks `<->` and `<~>`.
7. Drop words that hold `?`, `*` or an unknown glyph, after line position is fixed.
   Remove other non-letters.
8. Glyphs: cth, ckh, cph, cfh, ch and sh count one each; every other letter counts one.
9. Line-final word = last word of the line. Mid-line words = neither first nor last.
   A line is used if it has at least two words.
10. Bootstrap: resample lines with replacement, 200 draws, range ends at the 2.5th and
    97.5th percentiles (linear interpolation), seed 1518 plus the hand number.

The blind pass also reports the loader that deletes letters inside `{...}`.
A 20,000-draw range is printed for reference and decides nothing.

## Tolerances

- Lines: exact.
- Shortening: no draws, so it must match to the printed digit (rounds to the same 0.1%).
- Range ends: |difference| <= 4 * sqrt(SE_target^2 + SE_own^2) + 0.05 points.
  SE of one end = sd_boot * sqrt(q(1-q)/n) / phi(z_q), with q = 0.025, z_q = 1.96,
  phi the normal density, sd_boot the standard deviation of my 200 draws, n = the draws
  run by that side (200 for both unless the reviewed code shows otherwise).
- The call: each hand has shortening >= 5% and a lower range end above 0.
- A value that depends on set or dict order is reported over hash seeds 0 to 4. My script
  iterates no set.

## Deciding rows

For each hand: lines, shortening, lower end, upper end, and the call (>= 5%, low end > 0).
These are the values of the T187 table and F189. "200 bootstraps" is checked against the
code after the counts and decides nothing by itself.

Not deciding: the T169 Voynich B row (language B pages: words, means, shortening, range),
recounted as a check on the measure.

## Verdict rule

supported if every deciding value matches and the call follows. refuted if one fails, with
a concrete case. undecided if a check cannot run. Where a step is unstated, the reviewed
code's convention, read after the blind pass is pushed, is used for judging and listed in
unstated.csv.
