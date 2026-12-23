# T1388 plan: recount of T060 (issue #991)

Written before any count. Sources: results/t060.md, results/t058.md, the task
rows of T058 and T060, finding F071, the issue.

## Parse (blind reading)

1. File ZL3b-n.txt. Language A or B from `$L=` in each page header.
2. Lines: each paragraph locus (locus type starting with `P`) is one line.
3. Text: drop `<...>` tags and `{...}` comments; `<->` and `<~>` separate words.
   Take the first reading of `[a:b]`. Drop `@nnn;` codes.
4. Words split at `.` and `,`. Keep letters a-z, lowercased. Empty words vanish.
5. `{...}`: two loaders are counted, "kept" (braces removed, letters stay) and
   "deleted" (braces and letters removed).
6. Glyph: one EVA letter. Edge pair: (last letter of left word, first of right).
7. Position classes, exclusive: first pair of a line; else last pair of a line;
   else pair 2, 3, 4, 5, or 6+.

## Statistic (blind reading)

- One draw: sample min(1000, n) pairs without replacement, take the plug-in MI in
  bits, subtract the MI of the same sample with the right glyphs shuffled once.
- T060: mean of 5 draws. Recount: mean of 1,000 draws per cell (own draws).
- Deviation: |value - mean of the 7 positions| / that mean; maximum per language.

## Tolerances

- Pair counts: exact.
- Excess (each cell, and the F071 range ends): |T060 - own| <=
  4 sqrt(SE_target^2 + SE_own^2) + 0.0005, SE_own = sd/sqrt(own draws),
  SE_target = SE_own sqrt(own draws / 5).
- Maximum deviation: SE_target = sd of the statistic over tables of 5 draws,
  SE_own = SE_target sqrt(5 / own draws), plus 0.5 percentage point.
- No p or share rows are expected.

## Deciding rows

14 pair counts, 14 excess values, 4 range ends in F071, 2 maximum deviations,
and the call (every position within 30% of the mean in A and in B). Language
rows are out of scope.

## Decision

Judged under the reviewed code's convention for unstated steps, read only after
the blind pass is committed. If logged values need `{...}` letters deleted, judge
under that loader and report the committed loader beside it. Supported if every
deciding value matches and the call follows; refuted if one fails, with the
concrete case; undecided if a check cannot run.
